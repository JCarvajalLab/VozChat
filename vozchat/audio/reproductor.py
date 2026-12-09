"""Reproducción de audio PCM hacia dispositivos de salida y monitoreo opcional."""

from __future__ import annotations

import threading
from collections.abc import Callable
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


def normalizar_audio(
    muestras: np.ndarray,
    objetivo_rms: float = 0.14,
    pico_max: float = 0.92,
) -> np.ndarray:
    """Equilibra el volumen base de distintas voces manteniendo picos seguros."""
    if muestras is None or len(muestras) == 0:
        return muestras
    datos = np.asarray(muestras, dtype=np.float32)
    activas = datos[np.abs(datos) > 0.01]
    if len(activas) == 0:
        return datos
    rms = float(np.sqrt(np.mean(np.square(activas))))
    if rms <= 1e-5:
        return datos
    ganancia = max(0.2, min(5.0, objetivo_rms / rms))
    pico = float(np.max(np.abs(datos)))
    if pico > 0.0 and pico * ganancia > pico_max:
        ganancia = pico_max / pico
    return np.clip(datos * ganancia, -1.0, 1.0).astype(np.float32)


def calcular_factor_volumen(volumen: float = 1.0) -> float:
    """Convierte el volumen [0.0, 2.0] en ganancia perceptual."""
    nivel = max(0.0, min(2.0, float(volumen)))
    if nivel == 0.0:
        return 0.0
    return nivel ** 1.7 if nivel < 1.0 else nivel


def aplicar_volumen(muestras: np.ndarray, volumen: float = 1.0) -> np.ndarray:
    """Escala la amplitud usando curva perceptual en [0, 1] y lineal hasta 2.0."""
    factor = calcular_factor_volumen(volumen)
    datos = np.asarray(muestras, dtype=np.float32)
    if factor == 0.0:
        return np.zeros_like(datos, dtype=np.float32)
    if factor == 1.0:
        return datos
    return np.clip(datos * factor, -1.0, 1.0).astype(np.float32)


def calcular_nivel_audio(muestras: np.ndarray) -> float:
    """Devuelve el nivel RMS normalizado (0.0 a 1.0) para el medidor de prueba."""
    if muestras is None or len(muestras) == 0:
        return 0.0
    datos = np.asarray(muestras, dtype=np.float32)
    rms = float(np.sqrt(np.mean(np.square(datos))))
    return round(min(1.0, rms * 3.0), 3)


def _preparar_estereo(datos: np.ndarray) -> np.ndarray:
    """Convierte audio mono 1D a estéreo contiguo float32."""
    if datos.ndim == 1:
        return np.ascontiguousarray(np.column_stack((datos, datos)), dtype=np.float32)
    if datos.shape[1] == 1:
        return np.ascontiguousarray(np.repeat(datos, 2, axis=1), dtype=np.float32)
    return np.ascontiguousarray(datos, dtype=np.float32)


def _remuestrear(estereo: np.ndarray, orig_hz: int, destino_hz: int) -> np.ndarray:
    """Remuestrea audio estéreo usando interpolación lineal de NumPy."""
    if orig_hz == destino_hz or len(estereo) == 0:
        return estereo
    nuevo_largo = max(1, int(round(len(estereo) * (destino_hz / orig_hz))))
    x_orig = np.linspace(0.0, 1.0, num=len(estereo), endpoint=False)
    x_nuevo = np.linspace(0.0, 1.0, num=nuevo_largo, endpoint=False)
    canal_l = np.interp(x_nuevo, x_orig, estereo[:, 0])
    canal_r = np.interp(x_nuevo, x_orig, estereo[:, 1])
    return np.ascontiguousarray(np.column_stack((canal_l, canal_r)), dtype=np.float32)


def _reproducir_en_stream(
    audio_sd: Any,
    datos: np.ndarray,
    frecuencia: int,
    dispositivo: int | None,
    evento_detener: threading.Event,
    obtener_volumen: Callable[[], float] | None = None,
) -> None:
    """Reproduce usando OutputStream con callback (como sd.play) y frecuencia nativa."""
    estereo = _preparar_estereo(datos)
    frecuencia_real = frecuencia
    try:
        info = audio_sd.query_devices(dispositivo)
        nativa = int(info.get("default_samplerate", frecuencia))
        if nativa > 0 and nativa != frecuencia:
            estereo = _remuestrear(estereo, frecuencia, nativa)
            frecuencia_real = nativa
    except Exception:  # noqa: BLE001
        pass

    estado = {"pos": 0}
    terminado = threading.Event()
    callback_stop = getattr(audio_sd, "CallbackStop", StopIteration)

    def callback(outdata: np.ndarray, frames: int, _time_info: Any, _status: Any) -> None:
        if evento_detener.is_set():
            outdata.fill(0)
            raise callback_stop()
        inicio = estado["pos"]
        fin = inicio + frames
        trozo = estereo[inicio:fin]
        n = len(trozo)
        factor = calcular_factor_volumen(obtener_volumen()) if obtener_volumen is not None else 1.0
        if n > 0:
            if factor == 0.0:
                outdata[:n] = 0
            elif factor == 1.0:
                outdata[:n] = trozo
            else:
                np.clip(trozo * factor, -1.0, 1.0, out=outdata[:n])
        if n < frames:
            outdata[n:] = 0
            estado["pos"] = len(estereo)
            raise callback_stop()
        estado["pos"] = fin

    with audio_sd.OutputStream(
        samplerate=frecuencia_real,
        device=dispositivo,
        channels=2,
        dtype="float32",
        callback=callback,
        finished_callback=terminado.set,
    ):
        while not terminado.is_set() and not evento_detener.is_set():
            terminado.wait(0.05)


def reproducir_pcm(
    muestras: np.ndarray,
    frecuencia: int,
    dispositivo: int | None = None,
    bloquear: bool = True,
    volumen: float = 1.0,
    dispositivo_monitor: int | None = None,
    obtener_volumen: Callable[[], float] | None = None,
) -> None:
    """Reproduce muestras PCM en el dispositivo principal y opcionalmente en audífonos."""
    if muestras is None or len(muestras) == 0:
        raise ValueError("No hay muestras de audio para reproducir.")
    if frecuencia <= 0:
        raise ValueError("La frecuencia de muestreo debe ser mayor que cero.")

    audio_sd = _obtener_sd()
    error_portaudio = getattr(audio_sd, "PortAudioError", RuntimeError)
    usa_stream = hasattr(audio_sd, "OutputStream")
    datos = (
        np.asarray(muestras, dtype=np.float32)
        if (usa_stream and obtener_volumen is not None)
        else aplicar_volumen(muestras, volumen=volumen)
    )
    _EVENTO_DETENER.clear()

    if dispositivo_monitor is None or dispositivo_monitor == dispositivo:
        try:
            if usa_stream:
                if bloquear:
                    _reproducir_en_stream(
                        audio_sd,
                        datos,
                        frecuencia,
                        dispositivo,
                        _EVENTO_DETENER,
                        obtener_volumen=obtener_volumen,
                    )
                else:
                    threading.Thread(
                        target=_reproducir_en_stream,
                        args=(
                            audio_sd,
                            datos,
                            frecuencia,
                            dispositivo,
                            _EVENTO_DETENER,
                            obtener_volumen,
                        ),
                        daemon=True,
                    ).start()
            else:
                audio_sd.play(datos, samplerate=frecuencia, device=dispositivo)
                if bloquear:
                    audio_sd.wait()
        except error_portaudio as exc:
            raise ErrorReproduccion(f"No se pudo reproducir el audio: {exc}") from exc
        return

    errores: list[Exception] = []

    def _run(dev: int | None) -> None:
        try:
            _reproducir_en_stream(
                audio_sd,
                datos,
                frecuencia,
                dev,
                _EVENTO_DETENER,
                obtener_volumen=obtener_volumen,
            )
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
