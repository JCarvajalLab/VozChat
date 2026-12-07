"""Síntesis de voz Zero-Shot opcional usando Qwen3-TTS sobre clips .wav/.mp3 en voces/."""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import threading
import wave
from dataclasses import dataclass
from pathlib import Path

import numpy as np

from vozchat.rutas import carpeta_qwen, carpeta_voces, directorio_datos, ruta_worker_qwen
from vozchat.tts.edge import AudioGenerado, ErrorTTS

_SUBPROCESS_FLAGS = getattr(subprocess, "CREATE_NO_WINDOW", 0) if sys.platform == "win32" else 0
_WORKER_LOCK = threading.Lock()
_WORKER_PROC: subprocess.Popen[str] | None = None


@dataclass(frozen=True)
class VozQwen:
    """Clip de audio de referencia (.wav/.mp3) para clonación Zero-Shot con Qwen3-TTS."""

    nombre: str
    ruta_audio: Path


def _leer_wav_float32(ruta: Path) -> AudioGenerado:
    with wave.open(str(ruta), "rb") as wav:
        frecuencia = wav.getframerate()
        canales = wav.getnchannels()
        crudo = wav.readframes(wav.getnframes())
    datos = np.frombuffer(crudo, dtype=np.int16).astype(np.float32) / 32768.0
    if canales > 1:
        datos = datos.reshape(-1, canales).mean(axis=1)
    return AudioGenerado(muestras=datos, frecuencia=frecuencia)


def _worker_python() -> Path | None:
    candidato = carpeta_qwen() / "Scripts" / "python.exe"
    if candidato.exists():
        return candidato
    return None


def qwen_disponible() -> bool:
    """Indica si el entorno aislado .venv-qwen está disponible."""
    return _worker_python() is not None


def buscar_voces_qwen(directorio: Path | None = None) -> list[VozQwen]:
    """Escanea voces/ (hasta 1 subnivel) buscando clips .wav o .mp3 para Qwen3-TTS."""
    base = carpeta_voces() if directorio is None else directorio
    if not base.exists() or not base.is_dir():
        return []

    candidatos = (
        sorted(base.glob("*.wav"))
        + sorted(base.glob("*.mp3"))
        + sorted(base.glob("*/*.wav"))
        + sorted(base.glob("*/*.mp3"))
    )
    voces: list[VozQwen] = []
    vistos: set[str] = set()
    for ruta in candidatos:
        nombre = ruta.stem
        if nombre in vistos:
            continue
        vistos.add(nombre)
        voces.append(VozQwen(nombre=nombre, ruta_audio=ruta))
    return voces


def leer_texto_referencia_qwen(ruta_audio: Path) -> str:
    """Lee el archivo .txt homónimo usado para modo ICL en Qwen3-TTS, si existe."""
    txt_path = ruta_audio.with_suffix(".txt")
    if not txt_path.exists():
        return ""
    try:
        return txt_path.read_text(encoding="utf-8").strip()
    except OSError:
        return ""


def guardar_texto_referencia_qwen(
    nombre_voz: str,
    texto: str,
    directorio: Path | None = None,
) -> Path:
    """Guarda o elimina el .txt homónimo de un clip de referencia en voces/."""
    voces = buscar_voces_qwen(directorio)
    voz = next((v for v in voces if v.nombre == nombre_voz), None)
    if voz is None:
        raise ErrorTTS(f"No se encontró el clip '{nombre_voz}' (.wav/.mp3) en voces/.")

    txt_path = voz.ruta_audio.with_suffix(".txt")
    limpio = texto.strip()
    if not limpio:
        if txt_path.exists():
            txt_path.unlink()
    else:
        txt_path.write_text(limpio, encoding="utf-8")
    return txt_path


def estado_qwen(directorio: Path | None = None) -> dict[str, object]:
    """Devuelve disponibilidad, clips detectados y su texto de referencia para Qwen3-TTS."""
    voces = buscar_voces_qwen(directorio)
    items = []
    for v in voces:
        ref_txt = leer_texto_referencia_qwen(v.ruta_audio)
        items.append(
            {
                "nombre": v.nombre,
                "ref_text": ref_txt,
                "tiene_txt": bool(ref_txt),
            }
        )
    return {
        "disponible": qwen_disponible(),
        "ruta_instalacion": str(carpeta_qwen()),
        "voces": items,
    }


def detener_worker_qwen() -> None:
    """Cierra el worker persistente de Qwen3-TTS al cambiar de modo o salir."""
    global _WORKER_PROC  # noqa: PLW0603
    with _WORKER_LOCK:
        if _WORKER_PROC is not None:
            try:
                if _WORKER_PROC.stdin is not None:
                    _WORKER_PROC.stdin.close()
                _WORKER_PROC.terminate()
                _WORKER_PROC.wait(timeout=3)
            except Exception:  # noqa: BLE001
                try:
                    _WORKER_PROC.kill()
                except Exception:  # noqa: BLE001
                    pass
            _WORKER_PROC = None


def sintetizar_qwen(
    texto: str,
    nombre_voz: str,
    directorio: Path | None = None,
    idioma: str = "Spanish",
) -> AudioGenerado:
    """Genera AudioGenerado Zero-Shot usando Qwen3-TTS y el clip de referencia indicado."""
    global _WORKER_PROC  # noqa: PLW0603
    voces = buscar_voces_qwen(directorio)
    voz = next((v for v in voces if v.nombre == nombre_voz), None)
    if voz is None:
        raise ErrorTTS(f"No se encontró el clip '{nombre_voz}' (.wav/.mp3) en voces/.")

    worker = _worker_python()
    if worker is None:
        raise ErrorTTS("El entorno experimental .venv-qwen no está instalado.")

    with tempfile.TemporaryDirectory() as tmp:
        salida_wav = Path(tmp) / "qwen_salida.wav"
        peticion = json.dumps(
            {
                "text": texto,
                "ref_audio": str(voz.ruta_audio),
                "language": idioma,
                "output": str(salida_wav),
            }
        )

        with _WORKER_LOCK:
            if _WORKER_PROC is None or _WORKER_PROC.poll() is not None:
                _WORKER_PROC = subprocess.Popen(
                    [str(worker), str(ruta_worker_qwen()), "--serve"],
                    cwd=str(directorio_datos()),
                    stdin=subprocess.PIPE,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.DEVNULL,
                    text=True,
                    bufsize=1,
                    creationflags=_SUBPROCESS_FLAGS,
                )

            assert _WORKER_PROC.stdin is not None
            assert _WORKER_PROC.stdout is not None
            try:
                _WORKER_PROC.stdin.write(peticion + "\n")
                _WORKER_PROC.stdin.flush()
                respuesta_raw = _WORKER_PROC.stdout.readline()
            except Exception as exc:  # noqa: BLE001
                _WORKER_PROC.kill()
                _WORKER_PROC = None
                raise ErrorTTS(f"Error de comunicación con worker Qwen3: {exc}") from exc

            if not respuesta_raw:
                _WORKER_PROC.kill()
                _WORKER_PROC = None
                raise ErrorTTS("El worker Qwen3 cerró inesperadamente.")

            respuesta = json.loads(respuesta_raw)
            if not respuesta.get("ok"):
                raise ErrorTTS(f"Error en Qwen3-TTS: {respuesta.get('error', 'desconocido')}")

        if not salida_wav.exists():
            raise ErrorTTS("Qwen3-TTS no generó el archivo de audio.")
        return _leer_wav_float32(salida_wav)
