"""Reproducción de audio PCM hacia dispositivos de salida."""

from __future__ import annotations

from typing import Any

import numpy as np

try:
    import sounddevice as sd
except Exception:  # noqa: BLE001
    sd = None  # type: ignore[assignment]


class ErrorReproduccion(RuntimeError):
    """Error al reproducir audio en el dispositivo seleccionado."""


def _obtener_sd() -> Any:
    if sd is None:
        raise ErrorReproduccion("PortAudio / sounddevice no está disponible en este entorno.")
    return sd


def reproducir_pcm(
    muestras: np.ndarray,
    frecuencia: int,
    dispositivo: int | None = None,
    bloquear: bool = True,
) -> None:
    """Reproduce muestras PCM en el dispositivo de salida indicado."""
    if muestras is None or len(muestras) == 0:
        raise ValueError("No hay muestras de audio para reproducir.")
    if frecuencia <= 0:
        raise ValueError("La frecuencia de muestreo debe ser mayor que cero.")

    audio_sd = _obtener_sd()
    error_portaudio = getattr(audio_sd, "PortAudioError", RuntimeError)
    datos = np.asarray(muestras, dtype=np.float32)
    try:
        audio_sd.play(datos, samplerate=frecuencia, device=dispositivo)
        if bloquear:
            audio_sd.wait()
    except error_portaudio as exc:
        raise ErrorReproduccion(f"No se pudo reproducir el audio: {exc}") from exc


def detener_reproduccion() -> None:
    """Detiene cualquier reproducción en curso."""
    _obtener_sd().stop()
