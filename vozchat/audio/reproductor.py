"""Reproducción de audio PCM hacia dispositivos de salida."""

from __future__ import annotations

import numpy as np
import sounddevice as sd


class ErrorReproduccion(RuntimeError):
    """Error al reproducir audio en el dispositivo seleccionado."""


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

    datos = np.asarray(muestras, dtype=np.float32)
    try:
        sd.play(datos, samplerate=frecuencia, device=dispositivo)
        if bloquear:
            sd.wait()
    except sd.PortAudioError as exc:
        raise ErrorReproduccion(f"No se pudo reproducir el audio: {exc}") from exc


def detener_reproduccion() -> None:
    """Detiene cualquier reproducción en curso."""
    sd.stop()
