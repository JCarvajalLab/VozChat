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


def carpeta_rvc() -> Path:
    """Ruta del entorno aislado opcional de RVC (.venv-rvc)."""
    return directorio_datos() / ".venv-rvc"


def carpeta_xtts() -> Path:
    """Ruta del entorno aislado experimental de XTTS-v2 (.venv-xtts)."""
    return directorio_datos() / ".venv-xtts"


def ruta_worker_rvc() -> Path:
    """Ruta del script worker de RVC accesible tanto en código fuente como en .exe."""
    return directorio_recursos() / "vozchat" / "tts" / "_rvc_worker.py"


def ruta_worker_xtts() -> Path:
    """Ruta del script worker de XTTS-v2 accesible tanto en código fuente como en .exe."""
    return directorio_recursos() / "vozchat" / "tts" / "_xtts_worker.py"
