"""Motor TTS offline de respaldo usando Piper (modelos .onnx locales)."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import numpy as np

from vozchat.tts.edge import AudioGenerado, ErrorTTS

try:
    import piper_tts
except Exception:  # noqa: BLE001
    piper_tts = None  # type: ignore[assignment]

_RAIZ_PROYECTO = Path(__file__).resolve().parent.parent.parent
_DIRECTORIOS_DEFECTO = [_RAIZ_PROYECTO / "voces", _RAIZ_PROYECTO / "modelos_piper"]
_CACHE_VOCES: dict[Path, Any] = {}


def buscar_modelos_piper(directorios: list[Path] | None = None) -> list[Path]:
    """Busca archivos de modelo .onnx en las carpetas locales configuradas."""
    rutas = _DIRECTORIOS_DEFECTO if directorios is None else directorios
    modelos: list[Path] = []
    for carpeta in rutas:
        if carpeta.exists() and carpeta.is_dir():
            modelos.extend(sorted(carpeta.glob("*.onnx")))
    return modelos


def piper_disponible(directorios: list[Path] | None = None) -> bool:
    """Devuelve True si piper_tts está instalado y hay al menos un modelo .onnx."""
    return piper_tts is not None and len(buscar_modelos_piper(directorios)) > 0


def _cargar_voz(modelo_path: Path) -> Any:
    if piper_tts is None:
        raise ErrorTTS("piper-tts no está instalado en este entorno.")
    resuelta = modelo_path.resolve()
    if resuelta not in _CACHE_VOCES:
        _CACHE_VOCES[resuelta] = piper_tts.PiperVoice.load(resuelta)
    return _CACHE_VOCES[resuelta]


def sintetizar_piper_pcm(
    texto: str,
    modelo_path: Path | None = None,
    velocidad: float = 1.0,
    directorios: list[Path] | None = None,
) -> AudioGenerado:
    """Sintetiza texto offline usando Piper y devuelve audio PCM float32."""
    if not texto or not texto.strip():
        raise ValueError("El texto para sintetizar no puede estar vacío.")

    if modelo_path is None:
        modelos = buscar_modelos_piper(directorios)
        if not modelos:
            raise ErrorTTS(
                "No se encontró ningún modelo Piper (.onnx) en la carpeta voces/."
            )
        modelo_path = modelos[0]

    acotada = max(0.5, min(2.0, float(velocidad)))
    syn_cfg = (
        piper_tts.SynthesisConfig(length_scale=1.0 / acotada)
        if piper_tts is not None and hasattr(piper_tts, "SynthesisConfig")
        else None
    )

    try:
        voz = _cargar_voz(modelo_path)
        fragmentos: list[np.ndarray] = []
        frecuencia = 22050
        for chunk in voz.synthesize(texto, syn_config=syn_cfg):
            fragmentos.append(np.asarray(chunk.audio_float_array, dtype=np.float32))
            frecuencia = int(chunk.sample_rate)
    except ErrorTTS:
        raise
    except Exception as exc:  # noqa: BLE001
        raise ErrorTTS(f"Error al sintetizar offline con Piper: {exc}") from exc

    if not fragmentos:
        raise ErrorTTS("Piper no generó audio para el texto indicado.")

    return AudioGenerado(muestras=np.concatenate(fragmentos), frecuencia=frecuencia)
