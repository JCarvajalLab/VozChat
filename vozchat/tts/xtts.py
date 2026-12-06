"""Síntesis de voz Zero-Shot opcional usando XTTS-v2 sobre clips .wav/.mp3 en voces/."""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import threading
from dataclasses import dataclass
from pathlib import Path

from vozchat.rutas import carpeta_voces, carpeta_xtts, directorio_datos, ruta_worker_xtts
from vozchat.tts.edge import AudioGenerado, ErrorTTS
from vozchat.tts.rvc import _leer_wav_float32

_SUBPROCESS_FLAGS = getattr(subprocess, "CREATE_NO_WINDOW", 0) if sys.platform == "win32" else 0
_WORKER_LOCK = threading.Lock()
_WORKER_PROC: subprocess.Popen[str] | None = None


@dataclass(frozen=True)
class VozXTTS:
    """Clip de audio de referencia (.wav/.mp3) para clonación Zero-Shot con XTTS-v2."""

    nombre: str
    ruta_audio: Path


def _worker_python() -> Path | None:
    candidato = carpeta_xtts() / "Scripts" / "python.exe"
    if candidato.exists():
        return candidato
    return None


def xtts_disponible() -> bool:
    """Indica si el entorno aislado .venv-xtts está disponible."""
    return _worker_python() is not None


def buscar_voces_xtts(directorio: Path | None = None) -> list[VozXTTS]:
    """Escanea voces/ (hasta 1 subnivel) buscando clips .wav o .mp3 para XTTS-v2."""
    base = carpeta_voces() if directorio is None else directorio
    if not base.exists() or not base.is_dir():
        return []

    candidatos = (
        sorted(base.glob("*.wav"))
        + sorted(base.glob("*.mp3"))
        + sorted(base.glob("*/*.wav"))
        + sorted(base.glob("*/*.mp3"))
    )
    voces: list[VozXTTS] = []
    vistos: set[str] = set()
    for ruta in candidatos:
        nombre = ruta.stem
        if nombre in vistos:
            continue
        vistos.add(nombre)
        voces.append(VozXTTS(nombre=nombre, ruta_audio=ruta))
    return voces


def estado_xtts(directorio: Path | None = None) -> dict[str, object]:
    """Devuelve disponibilidad y clips detectados para XTTS-v2."""
    voces = buscar_voces_xtts(directorio)
    return {
        "disponible": xtts_disponible(),
        "ruta_instalacion": str(carpeta_xtts()),
        "voces": [{"nombre": v.nombre} for v in voces],
    }


def detener_worker_xtts() -> None:
    """Cierra el worker persistente de XTTS-v2 al salir de VozChat."""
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


def sintetizar_xtts(
    texto: str,
    nombre_voz: str,
    directorio: Path | None = None,
    idioma: str = "es",
) -> AudioGenerado:
    """Genera AudioGenerado Zero-Shot usando XTTS-v2 y el clip de referencia indicado."""
    global _WORKER_PROC  # noqa: PLW0603
    voces = buscar_voces_xtts(directorio)
    voz = next((v for v in voces if v.nombre == nombre_voz), None)
    if voz is None:
        raise ErrorTTS(f"No se encontró el clip '{nombre_voz}' (.wav/.mp3) en voces/.")

    worker = _worker_python()
    if worker is None:
        raise ErrorTTS("El entorno experimental .venv-xtts no está instalado.")

    with tempfile.TemporaryDirectory() as tmp:
        salida_wav = Path(tmp) / "xtts_salida.wav"
        peticion = json.dumps(
            {
                "text": texto,
                "speaker_wav": str(voz.ruta_audio),
                "language": idioma,
                "output": str(salida_wav),
            }
        )

        with _WORKER_LOCK:
            if _WORKER_PROC is None or _WORKER_PROC.poll() is not None:
                _WORKER_PROC = subprocess.Popen(
                    [str(worker), str(ruta_worker_xtts()), "--serve"],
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
                raise ErrorTTS(f"Error de comunicación con worker XTTS: {exc}") from exc

            if not respuesta_raw:
                _WORKER_PROC.kill()
                _WORKER_PROC = None
                raise ErrorTTS("El worker XTTS cerró inesperadamente.")

            respuesta = json.loads(respuesta_raw)
            if not respuesta.get("ok"):
                raise ErrorTTS(f"Error en XTTS-v2: {respuesta.get('error', 'desconocido')}")

        if not salida_wav.exists():
            raise ErrorTTS("XTTS-v2 no generó el archivo de audio.")
        return _leer_wav_float32(salida_wav)
