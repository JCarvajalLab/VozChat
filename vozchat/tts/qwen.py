"""Síntesis de voz Zero-Shot opcional usando Qwen3-TTS sobre clips .wav/.mp3 en voces/."""

from __future__ import annotations

import base64
import json
import subprocess
import sys
import tempfile
import threading
import wave
from collections.abc import Iterator
from dataclasses import dataclass
from pathlib import Path

import numpy as np

from vozchat.rutas import carpeta_qwen, carpeta_voces, directorio_datos, ruta_worker_qwen
from vozchat.tts.edge import AudioGenerado, ErrorTTS

_SUBPROCESS_FLAGS = getattr(subprocess, "CREATE_NO_WINDOW", 0) if sys.platform == "win32" else 0
_WORKER_LOCK = threading.Lock()
_STATE_LOCK = threading.Lock()
_WORKER_PROC: subprocess.Popen[str] | None = None
_WORKER_MOTOR: str | None = None
_WORKER_EPOCH: int = 0
_GPU_CACHE: dict[str, object] | None = None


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
    qwen_dir = carpeta_qwen()
    if (qwen_dir / ".instalando").exists():
        return None
    candidato = qwen_dir / "Scripts" / "python.exe"
    if not candidato.exists():
        return None
    site = qwen_dir / "Lib" / "site-packages"
    if not ((site / "faster_qwen3_tts").exists() or (site / "qwen_tts").exists()):
        return None
    return candidato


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


def _detectar_gpu_no_nvidia() -> str | None:
    """Consulta el nombre de GPU en Windows cuando no hay NVIDIA CUDA disponible."""
    if sys.platform != "win32":
        return None
    try:
        res = subprocess.run(
            [
                "powershell",
                "-NoProfile",
                "-Command",
                "(Get-CimInstance Win32_VideoController | Select-Object -ExpandProperty Name) -join '|'",
            ],
            capture_output=True,
            text=True,
            timeout=3,
            check=False,
            creationflags=_SUBPROCESS_FLAGS,
        )
    except Exception:  # noqa: BLE001
        return None

    if res.returncode != 0 or not res.stdout.strip():
        return None

    nombres = [n.strip() for n in res.stdout.strip().split("|") if n.strip()]
    prioridad = [
        n
        for n in nombres
        if any(tag in n.lower() for tag in ("amd", "radeon", "intel", "arc"))
    ]
    return (prioridad[0] if prioridad else nombres[0]) if nombres else None


def formatear_mensaje_gpu(gpu: dict[str, object] | None, idioma: str = "es") -> str:
    """Devuelve el mensaje de recomendación de GPU localizado en 'es' o 'en'."""
    if not gpu:
        return ""
    en = idioma == "en"
    disponible = bool(gpu.get("disponible", False))
    nombre = str(gpu.get("nombre") or "").strip()
    if not disponible:
        if nombre:
            return (
                f"{nombre} (not compatible: Qwen3 requires NVIDIA CUDA) — Use the TTS tab"
                if en
                else f"{nombre} (no compatible: Qwen3 requiere NVIDIA CUDA) — Usa la pestaña TTS"
            )
        return (
            "No NVIDIA CUDA GPU detected — Recommended: TTS tab (Edge-TTS / Piper)"
            if en
            else "Sin GPU NVIDIA CUDA detectada — Recomendado: pestaña TTS (Edge-TTS / Piper)"
        )

    vram_gb = float(gpu.get("vram_gb") or 0.0)
    rec = str(gpu.get("recomendacion") or "tts")
    if rec == "faster":
        sufijo = "Recommended: Qwen3 Fast (CUDA Graphs)" if en else "Recomendado: Qwen3 rápido (CUDA Graphs)"
    elif rec == "standard":
        sufijo = "Recommended: Qwen3 Standard (less VRAM)" if en else "Recomendado: Qwen3 estándar (menor VRAM)"
    else:
        sufijo = "Recommended: Edge-TTS / Piper (VRAM < 4 GB)" if en else "Recomendado: Edge-TTS / Piper (VRAM < 4 GB)"
    return f"{nombre} ({vram_gb:.1f} GB VRAM) — {sufijo}"


def detectar_gpu_vram(forzar: bool = False) -> dict[str, object]:
    """Detecta GPU NVIDIA y VRAM vía nvidia-smi para recomendar el mejor modo."""
    global _GPU_CACHE  # noqa: PLW0603
    if _GPU_CACHE is not None and not forzar:
        return dict(_GPU_CACHE)

    def _sin_nvidia() -> dict[str, object]:
        gpu_alterna = _detectar_gpu_no_nvidia()
        msg = (
            f"{gpu_alterna} (no compatible: Qwen3 requiere NVIDIA CUDA) — Usa la pestaña TTS"
            if gpu_alterna
            else "Sin GPU NVIDIA CUDA detectada — Recomendado: pestaña TTS (Edge-TTS / Piper)"
        )
        return {
            "disponible": False,
            "nombre": gpu_alterna,
            "vram_gb": 0.0,
            "recomendacion": "tts",
            "mensaje": msg,
        }

    try:
        res = subprocess.run(
            [
                "nvidia-smi",
                "--query-gpu=name,memory.total",
                "--format=csv,noheader,nounits",
            ],
            capture_output=True,
            text=True,
            timeout=4,
            check=False,
            creationflags=_SUBPROCESS_FLAGS,
        )
    except Exception:  # noqa: BLE001
        sin_gpu = _sin_nvidia()
        _GPU_CACHE = sin_gpu
        return dict(sin_gpu)

    if res.returncode != 0 or not res.stdout.strip():
        sin_gpu = _sin_nvidia()
        _GPU_CACHE = sin_gpu
        return dict(sin_gpu)

    primera = res.stdout.strip().splitlines()[0]
    partes = primera.split(",", 1)
    if len(partes) != 2:
        sin_gpu = _sin_nvidia()
        _GPU_CACHE = sin_gpu
        return dict(sin_gpu)

    nombre = partes[0].strip()
    try:
        vram_mib = float(partes[1].strip())
    except ValueError:
        sin_gpu = _sin_nvidia()
        _GPU_CACHE = sin_gpu
        return dict(sin_gpu)

    vram_gb = round(vram_mib / 1024.0, 1)
    if vram_gb >= 6.0:
        rec = "faster"
        msg = f"{nombre} ({vram_gb:.1f} GB VRAM) — Recomendado: Qwen3 rápido (CUDA Graphs)"
    elif vram_gb >= 4.0:
        rec = "standard"
        msg = f"{nombre} ({vram_gb:.1f} GB VRAM) — Recomendado: Qwen3 estándar (menor VRAM)"
    else:
        rec = "tts"
        msg = f"{nombre} ({vram_gb:.1f} GB VRAM) — Recomendado: Edge-TTS / Piper (VRAM < 4 GB)"

    info: dict[str, object] = {
        "disponible": True,
        "nombre": nombre,
        "vram_gb": vram_gb,
        "recomendacion": rec,
        "mensaje": msg,
    }
    _GPU_CACHE = info
    return dict(info)


def validar_motor_qwen(
    motor: str, gpu: dict[str, object] | None = None
) -> tuple[bool, str]:
    """Valida si la GPU actual cumple la VRAM mínima para el motor Qwen3 elegido."""
    info = gpu if gpu is not None else detectar_gpu_vram()
    vram = float(info.get("vram_gb", 0.0) or 0.0)
    if motor == "faster":
        if vram >= 6.0:
            return True, ""
        return False, "Qwen3 Rápido requiere al menos 6 GB de VRAM."
    if motor == "standard":
        if vram >= 4.0:
            return True, ""
        return False, "Qwen3 Estándar requiere al menos 4 GB de VRAM."
    return False, f"Motor Qwen3 no reconocido: {motor}"


def estado_qwen(directorio: Path | None = None) -> dict[str, object]:
    """Devuelve disponibilidad, GPU detectada, clips y texto de referencia para Qwen3-TTS."""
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
        "gpu": detectar_gpu_vram(),
        "voces": items,
    }


def _cerrar_proceso(proc: subprocess.Popen[str] | None, forzar: bool = False) -> None:
    if proc is None:
        return
    try:
        if forzar:
            proc.kill()
            proc.wait(timeout=2)
        else:
            if proc.stdin is not None:
                proc.stdin.close()
            proc.terminate()
            proc.wait(timeout=3)
    except Exception:  # noqa: BLE001
        try:
            proc.kill()
        except Exception:  # noqa: BLE001
            pass


def _invalidar_proceso_si_es(
    proc: subprocess.Popen[str] | None, forzar: bool = True
) -> None:
    global _WORKER_MOTOR, _WORKER_PROC  # noqa: PLW0603
    if proc is None:
        return
    with _STATE_LOCK:
        if _WORKER_PROC is proc:
            _WORKER_PROC = None
            _WORKER_MOTOR = None
    _cerrar_proceso(proc, forzar=forzar)


def _asegurar_worker_iniciado(
    worker: Path,
    motor: str = "faster",
    expected_epoch: int | None = None,
) -> subprocess.Popen[str]:
    global _WORKER_EPOCH, _WORKER_MOTOR, _WORKER_PROC  # noqa: PLW0603
    viejo: subprocess.Popen[str] | None = None
    with _STATE_LOCK:
        if _WORKER_PROC is not None and _WORKER_PROC.poll() is None and _WORKER_MOTOR != motor:
            viejo = _WORKER_PROC
            _WORKER_PROC = None
            _WORKER_MOTOR = None
            _WORKER_EPOCH += 1
    if viejo is not None:
        _cerrar_proceso(viejo)

    with _STATE_LOCK:
        if expected_epoch is not None and expected_epoch != _WORKER_EPOCH:
            raise RuntimeError("Precalentamiento Qwen3 cancelado por cambio de motor.")
        if _WORKER_PROC is None or _WORKER_PROC.poll() is not None:
            _WORKER_PROC = subprocess.Popen(
                [str(worker), str(ruta_worker_qwen()), "--serve", "--engine", motor],
                cwd=str(directorio_datos()),
                stdin=subprocess.PIPE,
                stdout=subprocess.PIPE,
                stderr=subprocess.DEVNULL,
                text=True,
                bufsize=1,
                creationflags=_SUBPROCESS_FLAGS,
            )
            _WORKER_MOTOR = motor
        return _WORKER_PROC


def precalentar_worker_qwen(directorio: Path | None = None, motor: str = "faster") -> None:
    """Inicia y calienta el worker Qwen3 en segundo plano para agilizar la primera frase."""
    global _WORKER_EPOCH  # noqa: PLW0603
    worker = _worker_python()
    if worker is None:
        return

    voces = buscar_voces_qwen(directorio)
    ref_audio = str(voces[0].ruta_audio) if voces else ""
    with _STATE_LOCK:
        _WORKER_EPOCH += 1
        mi_epoch = _WORKER_EPOCH

    def _tarea() -> None:
        peticion = json.dumps({"action": "warmup", "ref_audio": ref_audio})
        with _WORKER_LOCK:
            with _STATE_LOCK:
                if mi_epoch != _WORKER_EPOCH:
                    return
            proc: subprocess.Popen[str] | None = None
            try:
                proc = _asegurar_worker_iniciado(worker, motor, expected_epoch=mi_epoch)
                assert proc.stdin is not None
                assert proc.stdout is not None
                proc.stdin.write(peticion + "\n")
                proc.stdin.flush()
                if not proc.stdout.readline():
                    _invalidar_proceso_si_es(proc, forzar=True)
            except Exception:  # noqa: BLE001
                _invalidar_proceso_si_es(proc, forzar=True)

    threading.Thread(target=_tarea, daemon=True).start()


def sintetizar_qwen_stream(
    texto: str,
    nombre_voz: str,
    directorio: Path | None = None,
    idioma: str = "Spanish",
    motor: str = "faster",
) -> Iterator[AudioGenerado]:
    """Genera bloques AudioGenerado en streaming conforme el worker produce audio."""
    global _WORKER_PROC  # noqa: PLW0603
    voces = buscar_voces_qwen(directorio)
    voz = next((v for v in voces if v.nombre == nombre_voz), None)
    if voz is None:
        raise ErrorTTS(f"No se encontró el clip '{nombre_voz}' (.wav/.mp3) en voces/.")

    worker = _worker_python()
    if worker is None:
        raise ErrorTTS("El entorno experimental .venv-qwen no está instalado.")

    peticion = json.dumps(
        {
            "action": "stream",
            "text": texto,
            "ref_audio": str(voz.ruta_audio),
            "language": idioma,
        }
    )

    with _WORKER_LOCK:
        proc = _asegurar_worker_iniciado(worker, motor)
        assert proc.stdin is not None
        assert proc.stdout is not None
        try:
            proc.stdin.write(peticion + "\n")
            proc.stdin.flush()
        except Exception as exc:  # noqa: BLE001
            _invalidar_proceso_si_es(proc, forzar=True)
            raise ErrorTTS(f"Error de comunicación con worker Qwen3: {exc}") from exc

        while True:
            respuesta_raw = proc.stdout.readline()
            if not respuesta_raw:
                _invalidar_proceso_si_es(proc, forzar=True)
                raise ErrorTTS("El worker Qwen3 cerró inesperadamente.")

            respuesta = json.loads(respuesta_raw)
            if "chunk" in respuesta:
                crudo = base64.b64decode(str(respuesta["chunk"]))
                muestras = np.frombuffer(crudo, dtype=np.int16).astype(np.float32) / 32768.0
                yield AudioGenerado(muestras=muestras, frecuencia=int(respuesta.get("sr", 24000)))
                continue

            if not respuesta.get("ok"):
                raise ErrorTTS(f"Error en Qwen3-TTS: {respuesta.get('error', 'desconocido')}")
            if respuesta.get("done"):
                break


def detener_worker_qwen() -> None:
    """Cierra de inmediato el worker persistente de Qwen3-TTS sin bloquear por locks activos."""
    global _WORKER_EPOCH, _WORKER_MOTOR, _WORKER_PROC  # noqa: PLW0603
    with _STATE_LOCK:
        _WORKER_EPOCH += 1
        proc = _WORKER_PROC
        _WORKER_PROC = None
        _WORKER_MOTOR = None
    _cerrar_proceso(proc, forzar=True)


def sintetizar_qwen(
    texto: str,
    nombre_voz: str,
    directorio: Path | None = None,
    idioma: str = "Spanish",
    motor: str = "faster",
) -> AudioGenerado:
    """Genera AudioGenerado Zero-Shot usando Qwen3-TTS y el clip de referencia indicado."""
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
            proc = _asegurar_worker_iniciado(worker, motor)
            assert proc.stdin is not None
            assert proc.stdout is not None
            try:
                proc.stdin.write(peticion + "\n")
                proc.stdin.flush()
                respuesta_raw = proc.stdout.readline()
            except Exception as exc:  # noqa: BLE001
                _invalidar_proceso_si_es(proc, forzar=True)
                raise ErrorTTS(f"Error de comunicación con worker Qwen3: {exc}") from exc

            if not respuesta_raw:
                _invalidar_proceso_si_es(proc, forzar=True)
                raise ErrorTTS("El worker Qwen3 cerró inesperadamente.")

            respuesta = json.loads(respuesta_raw)
            if not respuesta.get("ok"):
                raise ErrorTTS(f"Error en Qwen3-TTS: {respuesta.get('error', 'desconocido')}")

        if not salida_wav.exists():
            raise ErrorTTS("Qwen3-TTS no generó el archivo de audio.")
        return _leer_wav_float32(salida_wav)
