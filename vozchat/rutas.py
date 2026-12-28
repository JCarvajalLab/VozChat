"""Resolución de rutas portables para ejecución en Python o empaquetado con PyInstaller."""

from __future__ import annotations

import sys
from pathlib import Path


def esta_empaquetado() -> bool:
    """Indica si VozChat corre dentro de un ejecutable PyInstaller."""
    return bool(getattr(sys, "frozen", False))


def directorio_datos() -> Path:
    """Carpeta persistente del usuario (junto a VozChat.exe o raíz del proyecto)."""
    if esta_empaquetado():
        return Path(sys.executable).resolve().parent
    return Path(__file__).resolve().parent.parent


def directorio_recursos() -> Path:
    """Carpeta donde viven los recursos empaquetados (web, scripts)."""
    if esta_empaquetado():
        meipass = getattr(sys, "_MEIPASS", None)
        if meipass:
            return Path(meipass)
        return Path(sys.executable).resolve().parent
    return Path(__file__).resolve().parent.parent


def carpeta_web() -> Path:
    """Ruta de la interfaz web local."""
    return directorio_recursos() / "vozchat" / "web"


def carpeta_voces() -> Path:
    """Ruta donde el usuario guarda sus modelos .pth, .index u .onnx."""
    return directorio_datos() / "voces"


def carpeta_cache() -> Path:
    """Ruta de caché local de audio y frases rápidas."""
    return directorio_datos() / "cache"


def carpeta_qwen() -> Path:
    """Ruta del entorno aislado experimental de Qwen3-TTS (.venv-qwen)."""
    return directorio_datos() / ".venv-qwen"


def ruta_worker_qwen() -> Path:
    """Ruta del script worker de Qwen3-TTS accesible tanto en código fuente como en .exe."""
    return directorio_recursos() / "vozchat" / "tts" / "_qwen_worker.py"


def carpeta_whisper() -> Path:
    """Ruta del entorno aislado opcional de dictado por voz (.venv-whisper)."""
    return directorio_datos() / ".venv-whisper"


def ruta_worker_whisper() -> Path:
    """Ruta del script worker de faster-whisper accesible tanto en código fuente como en .exe."""
    return directorio_recursos() / "vozchat" / "audio" / "_whisper_worker.py"
