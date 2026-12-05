"""Conversión de voz personalizada opcional usando RVC (modelos .pth locales)."""

from __future__ import annotations

import importlib
import json
import re
import subprocess
import sys
import tempfile
import threading
import wave
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np

from vozchat.rutas import carpeta_rvc, carpeta_voces, directorio_datos, ruta_worker_rvc
from vozchat.tts.edge import AudioGenerado, ErrorTTS

_SUBPROCESS_FLAGS = getattr(subprocess, "CREATE_NO_WINDOW", 0) if sys.platform == "win32" else 0
_CUDA_WORKER_CACHE: bool | None = None
_WORKER_LOCK = threading.Lock()
_WORKER_PROC: subprocess.Popen[str] | None = None


@dataclass(frozen=True)
class ModeloRVC:
    """Representa un modelo RVC (.pth) detectado en voces/."""

    nombre: str
    ruta_pth: Path
    ruta_index: Path | None = None


def _importar_opcional(nombre: str) -> Any | None:
    try:
        return importlib.import_module(nombre)
    except Exception:  # noqa: BLE001
        return None


def _worker_python() -> Path | None:
    candidato = carpeta_rvc() / "Scripts" / "python.exe"
    if candidato.exists():
        return candidato
    return None


def rvc_backend_disponible() -> bool:
    """Indica si rvc_python está instalado en el entorno actual o en .venv-rvc."""
    return _importar_opcional("rvc_python.infer") is not None or _worker_python() is not None


def gpu_cuda_disponible() -> bool:
    """Indica si PyTorch detecta una GPU NVIDIA con CUDA disponible."""
    global _CUDA_WORKER_CACHE  # noqa: PLW0603
    torch = _importar_opcional("torch")
    if torch is not None:
        try:
            return bool(torch.cuda.is_available())
        except Exception:  # noqa: BLE001
            return False

    worker = _worker_python()
    if worker is None:
        return False
    if _CUDA_WORKER_CACHE is not None:
        return _CUDA_WORKER_CACHE
    try:
        res = subprocess.run(
            [str(worker), str(ruta_worker_rvc()), "--check-cuda"],
            cwd=str(directorio_datos()),
            capture_output=True,
            text=True,
            timeout=15,
            check=False,
            creationflags=_SUBPROCESS_FLAGS,
        )
        disponible = res.returncode == 0 and res.stdout.strip() == "1"
        if disponible:
            _CUDA_WORKER_CACHE = True
        return disponible
    except Exception:  # noqa: BLE001
        return False


def _buscar_index_para_pth(pth: Path, base: Path) -> Path | None:
    """Encuentra el archivo .index correspondiente a un modelo .pth."""
    index_hermano = pth.with_suffix(".index")
    if index_hermano.exists():
        return index_hermano

    indices = sorted(pth.parent.glob("*.index"))
    nombre = pth.stem
    coincidentes = [i for i in indices if nombre.lower() in i.stem.lower()]
    if coincidentes:
        return coincidentes[0]

    alias = re.sub(
        r"(_e\d+|_s\d+|_\d+e|_v\d+|_20\d{2}|_by[a-z0-9]+)+$",
        "",
        nombre,
        flags=re.IGNORECASE,
    )
    primer_token = nombre.split("_")[0]
    for indice in indices:
        stem_lower = indice.stem.lower()
        if (alias and alias.lower() in stem_lower) or (
            len(primer_token) >= 4 and primer_token.lower() in stem_lower
        ):
            return indice

    if pth.parent != base and indices:
        return indices[0]
    return None


def buscar_modelos_rvc(directorio: Path | None = None) -> list[ModeloRVC]:
    """Escanea voces/ (hasta 1 subnivel) buscando modelos .pth y su .index opcional."""
    base = carpeta_voces() if directorio is None else directorio
    if not base.exists() or not base.is_dir():
        return []

    candidatos = sorted(base.glob("*.pth")) + sorted(base.glob("*/*.pth"))
    modelos: list[ModeloRVC] = []
    nombres_vistos: set[str] = set()

    for pth in candidatos:
        nombre = pth.stem
        if nombre in nombres_vistos:
            continue
        nombres_vistos.add(nombre)
        ruta_index = _buscar_index_para_pth(pth, base)
        modelos.append(ModeloRVC(nombre=nombre, ruta_pth=pth, ruta_index=ruta_index))
    return modelos


def parametros_recomendados_rvc(modelo: ModeloRVC) -> dict[str, float | str]:
    """Calcula parámetros RVC recomendados según la presencia y tamaño del .index."""
    if modelo.ruta_index is None:
        return {"rvc_index_rate": 0.0, "rvc_protect": 0.35, "rvc_modo": "rmvpe"}
    try:
        mb = modelo.ruta_index.stat().st_size / (1024 * 1024)
    except OSError:
        return {"rvc_index_rate": 0.75, "rvc_protect": 0.33, "rvc_modo": "rmvpe"}
    if mb < 15:
        return {"rvc_index_rate": 0.60, "rvc_protect": 0.35, "rvc_modo": "rmvpe"}
    if mb <= 80:
        return {"rvc_index_rate": 0.75, "rvc_protect": 0.33, "rvc_modo": "rmvpe"}
    return {"rvc_index_rate": 0.85, "rvc_protect": 0.30, "rvc_modo": "rmvpe"}


def estado_rvc(directorio: Path | None = None) -> dict[str, object]:
    """Devuelve el estado actual de RVC, GPU, ruta de instalación y modelos."""
    modelos = buscar_modelos_rvc(directorio)
    backend_ok = rvc_backend_disponible()
    gpu_ok = gpu_cuda_disponible()
    return {
        "backend_disponible": backend_ok,
        "gpu_disponible": gpu_ok,
        "ruta_instalacion": str(carpeta_rvc()),
        "modelos": [
            {
                "nombre": m.nombre,
                "tiene_index": m.ruta_index is not None,
                "recomendado": parametros_recomendados_rvc(m),
            }
            for m in modelos
        ],
    }


def _guardar_wav_int16(ruta: Path, muestras: np.ndarray, frecuencia: int) -> None:
    mono = muestras if muestras.ndim == 1 else muestras.mean(axis=1)
    pcm16 = np.clip(mono * 32767.0, -32768, 32767).astype(np.int16)
    with wave.open(str(ruta), "wb") as wav:
        wav.setnchannels(1)
        wav.setsampwidth(2)
        wav.setframerate(frecuencia)
        wav.writeframes(pcm16.tobytes())


def _leer_wav_float32(ruta: Path) -> AudioGenerado:
    with wave.open(str(ruta), "rb") as wav:
        frecuencia = wav.getframerate()
        canales = wav.getnchannels()
        crudo = wav.readframes(wav.getnframes())
    datos = np.frombuffer(crudo, dtype=np.int16).astype(np.float32) / 32768.0
    if canales > 1:
        datos = datos.reshape(-1, canales).mean(axis=1)
    return AudioGenerado(muestras=datos, frecuencia=frecuencia)


def _inferir_con_worker_persistente(
    worker: Path,
    modelo: ModeloRVC,
    pitch: int,
    entrada_wav: Path,
    salida_wav: Path,
    index_rate: float = 0.75,
    protect: float = 0.33,
    f0method: str = "rmvpe",
) -> None:
    """Mantiene vivo el proceso de .venv-rvc para que el modelo quede cargado en GPU."""
    global _WORKER_PROC  # noqa: PLW0603
    peticion = json.dumps(
        {
            "model": str(modelo.ruta_pth),
            "index": str(modelo.ruta_index) if modelo.ruta_index else "",
            "pitch": pitch,
            "index_rate": index_rate,
            "protect": protect,
            "f0method": f0method,
            "input": str(entrada_wav),
            "output": str(salida_wav),
        }
    )

    with _WORKER_LOCK:
        if _WORKER_PROC is None or _WORKER_PROC.poll() is not None:
            _WORKER_PROC = subprocess.Popen(
                [str(worker), str(ruta_worker_rvc()), "--serve"],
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
            raise ErrorTTS(f"Error de comunicación con worker RVC: {exc}") from exc

        if not respuesta_raw:
            _WORKER_PROC.kill()
            _WORKER_PROC = None
            raise ErrorTTS("El worker RVC cerró inesperadamente.")

        respuesta = json.loads(respuesta_raw)
        if not respuesta.get("ok"):
            detalle = str(respuesta.get("error", "desconocido"))
            if "PytorchStreamReader" in detalle:
                raise ErrorTTS(
                    f"El archivo '{modelo.ruta_pth.name}' parece estar dañado o incompleto. "
                    "Vuelve a importarlo."
                )
            raise ErrorTTS(f"Error en worker RVC: {detalle}")


def detener_worker_rvc() -> None:
    """Cierra el proceso worker persistente de RVC si está activo."""
    global _WORKER_PROC  # noqa: PLW0603
    with _WORKER_LOCK:
        if _WORKER_PROC is not None:
            try:
                if _WORKER_PROC.poll() is None:
                    _WORKER_PROC.terminate()
                    _WORKER_PROC.wait(timeout=3)
            except Exception:  # noqa: BLE001
                try:
                    _WORKER_PROC.kill()
                except Exception:  # noqa: BLE001
                    pass
            finally:
                _WORKER_PROC = None


def convertir_con_rvc(
    audio: AudioGenerado,
    nombre_modelo: str,
    pitch: int = 0,
    directorio: Path | None = None,
    index_rate: float = 0.75,
    protect: float = 0.33,
    f0method: str = "rmvpe",
) -> AudioGenerado:
    """Convierte el timbre de AudioGenerado usando el modelo RVC indicado."""
    modelos = buscar_modelos_rvc(directorio)
    modelo = next((m for m in modelos if m.nombre == nombre_modelo), None)
    if modelo is None:
        raise ErrorTTS(f"No se encontró el modelo RVC '{nombre_modelo}' en voces/.")

    modulo_rvc = _importar_opcional("rvc_python.infer")
    worker = _worker_python()
    if modulo_rvc is None and worker is None:
        raise ErrorTTS(
            "RVC no está instalado. Instálalo opcionalmente en .venv-rvc."
        )

    pitch_acotado = max(-12, min(12, int(pitch)))
    index_acotado = max(0.0, min(1.0, float(index_rate)))
    protect_acotado = max(0.0, min(0.5, float(protect)))
    metodo_f0 = f0method if f0method in {"rmvpe", "pm", "harvest"} else "rmvpe"

    try:
        with tempfile.TemporaryDirectory() as tmp:
            entrada_wav = Path(tmp) / "entrada.wav"
            salida_wav = Path(tmp) / "salida.wav"
            _guardar_wav_int16(entrada_wav, audio.muestras, audio.frecuencia)

            if modulo_rvc is not None:
                dispositivo = "cuda:0" if gpu_cuda_disponible() else "cpu:0"
                infer = modulo_rvc.RVCInference(device=dispositivo)
                infer.load_model(
                    str(modelo.ruta_pth),
                    index_path=str(modelo.ruta_index) if modelo.ruta_index else "",
                )
                infer.set_params(
                    f0up_key=pitch_acotado,
                    f0method=metodo_f0,
                    index_rate=index_acotado,
                    protect=protect_acotado,
                    rms_mix_rate=0.25,
                )
                infer.infer_file(str(entrada_wav), str(salida_wav))
            else:
                assert worker is not None
                _inferir_con_worker_persistente(
                    worker,
                    modelo,
                    pitch_acotado,
                    entrada_wav,
                    salida_wav,
                    index_rate=index_acotado,
                    protect=protect_acotado,
                    f0method=metodo_f0,
                )

            if not salida_wav.exists():
                raise ErrorTTS("RVC no generó el archivo de audio convertido.")
            return _leer_wav_float32(salida_wav)
    except ErrorTTS:
        raise
    except Exception as exc:  # noqa: BLE001
        raise ErrorTTS(f"Error al convertir voz con RVC: {exc}") from exc
