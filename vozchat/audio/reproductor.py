"""Reproducción de audio PCM hacia dispositivos de salida y monitoreo opcional."""

from __future__ import annotations

import threading
from typing import Any

import numpy as np

try:
    import sounddevice as sd
except Exception:  # noqa: BLE001
    sd = None  # type: ignore[assignment]


class ErrorReproduccion(RuntimeError):
    """Error al reproducir audio en el dispositivo seleccionado."""


_EVENTO_DETENER = threading.Event()


def _obtener_sd() -> Any:
    if sd is None:
        raise ErrorReproduccion("PortAudio / sounddevice no está disponible en este entorno.")
    return sd


def aplicar_volumen(muestras: np.ndarray, volumen: float = 1.0) -> np.ndarray:
    """Escala la amplitud de las muestras respetando el rango [-1.0, 1.0]."""
    factor = max(0.0, min(2.0, float(volumen)))
    datos = np.asarray(muestras, dtype=np.float32)
    if factor == 1.0:
        return datos
    return np.clip(datos * factor, -1.0, 1.0)


def calcular_nivel_audio(muestras: np.ndarray) -> float:
    """Devuelve el nivel RMS normalizado (0.0 a 1.0) para el medidor de prueba."""
    if muestras is None or len(muestras) == 0:
        return 0.0
    datos = np.asarray(muestras, dtype=np.float32)
    rms = float(np.sqrt(np.mean(np.square(datos))))
    return round(min(1.0, rms * 3.0), 3)


def _preparar_estereo(datos: np.ndarray) -> np.ndarray:
    """Convierte audio mono 1D a estéreo contiguo float32 para compatibilidad con DirectSound."""
    if datos.ndim == 1:
        return np.ascontiguousarray(np.column_stack((datos, datos)), dtype=np.float32)
    if datos.shape[1] == 1:
        return np.ascontiguousarray(np.repeat(datos, 2, axis=1), dtype=np.float32)
    return np.ascontiguousarray(datos, dtype=np.float32)


def _reproducir_en_stream(
    audio_sd: Any,
    datos: np.ndarray,
    frecuencia: int,
    dispositivo: int | None,
    evento_detener: threading.Event,
) -> None:
    """Escribe audio en bloques en un OutputStream para poder detenerlo de inmediato."""
    estereo = _preparar_estereo(datos)
    bloque = 1024
    posicion = 0

    with audio_sd.OutputStream(
        samplerate=frecuencia,
        device=dispositivo,
        channels=2,
        dtype="float32",
        latency="low",
    ) as stream:
        while posicion < len(estereo) and not evento_detener.is_set():
            trozo = estereo[posicion : posicion + bloque]
            stream.write(trozo)
            posicion += bloque
        if not evento_detener.is_set():
            evento_detener.wait(0.18)


def reproducir_pcm(
    muestras: np.ndarray,
    frecuencia: int,
    dispositivo: int | None = None,
    bloquear: bool = True,
    volumen: float = 1.0,
    dispositivo_monitor: int | None = None,
) -> None:
    """Reproduce muestras PCM en el dispositivo principal y opcionalmente en audífonos."""
    if muestras is None or len(muestras) == 0:
        raise ValueError("No hay muestras de audio para reproducir.")
    if frecuencia <= 0:
        raise ValueError("La frecuencia de muestreo debe ser mayor que cero.")

    audio_sd = _obtener_sd()
    error_portaudio = getattr(audio_sd, "PortAudioError", RuntimeError)
    datos = aplicar_volumen(muestras, volumen=volumen)
    _EVENTO_DETENER.clear()

    if dispositivo_monitor is None or dispositivo_monitor == dispositivo:
        try:
            audio_sd.play(datos, samplerate=frecuencia, device=dispositivo)
            if bloquear:
                audio_sd.wait()
        except error_portaudio as exc:
            raise ErrorReproduccion(f"No se pudo reproducir el audio: {exc}") from exc
        return

    errores: list[Exception] = []

    def _run(dev: int | None) -> None:
        try:
            _reproducir_en_stream(audio_sd, datos, frecuencia, dev, _EVENTO_DETENER)
        except Exception as exc:  # noqa: BLE001
            errores.append(exc)

    hilo_principal = threading.Thread(target=_run, args=(dispositivo,), daemon=True)
    hilo_monitor = threading.Thread(target=_run, args=(dispositivo_monitor,), daemon=True)
    hilo_principal.start()
    hilo_monitor.start()

    if bloquear:
        hilo_principal.join()
        hilo_monitor.join()
        if errores:
            raise ErrorReproduccion(f"No se pudo reproducir el audio: {errores[0]}")


def detener_reproduccion() -> None:
    """Detiene cualquier reproducción en curso (principal y monitoreo)."""
    _EVENTO_DETENER.set()
    _obtener_sd().stop()
