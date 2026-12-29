"""Mezclador en tiempo real: micrófono físico + voz TTS/RVC hacia CABLE Input."""

from __future__ import annotations

import threading
from collections import deque
from collections.abc import Callable
from typing import Any

import numpy as np

from vozchat.audio.reproductor import (
    ErrorReproduccion,
    _obtener_sd,
    _preparar_estereo,
    _remuestrear,
    calcular_factor_volumen,
)

_BLOQUE_FRAMES = 1024
_LATENCIA_STREAM = 0.06
_VACIO_ESTEREO = np.zeros((0, 2), dtype=np.float32)


def _consultar_frecuencia(audio_sd: Any, dispositivo: int | None, defecto: int = 48000) -> int:
    try:
        info = audio_sd.query_devices(dispositivo)
        hz = int(float(info.get("default_samplerate", defecto)))
        return hz if hz > 0 else defecto
    except Exception:  # noqa: BLE001
        return defecto


class MezcladorMicrofono:
    """Mantiene un puente vivo de micrófono y mezcla frases TTS sin eco en audífonos."""

    def __init__(self) -> None:
        self._estado_lock = threading.Lock()
        self._mic_lock = threading.Lock()
        self._tts_lock = threading.Lock()
        self._stream_in: Any | None = None
        self._stream_out: Any | None = None
        self._activo = False
        self._silenciado = False
        self._microfono_id: int | None = None
        self._salida_id: int | None = None
        self._frecuencia_salida = 48000
        self._frecuencia_entrada = 48000
        self._cola_mic: deque[np.ndarray] = deque(maxlen=12)
        self._mic_residual: np.ndarray = _VACIO_ESTEREO
        self._nivel_mic = 0.0
        self._tts_audio: np.ndarray | None = None
        self._tts_pos = 0
        self._tts_volumen: float = 1.0
        self._tts_obtener_volumen: Callable[[], float] | None = None
        self._tts_evento: threading.Event | None = None
        self._tap_dictado: Callable[[np.ndarray, int], None] | None = None
        self._tap_lock = threading.Lock()

    def esta_activo(self) -> bool:
        """Indica si el puente de micrófono está abierto."""
        with self._estado_lock:
            return self._activo

    def esta_silenciado(self) -> bool:
        """Indica si el micrófono físico está silenciado (el TTS sigue saliendo)."""
        return self._silenciado

    def nivel_microfono(self) -> float:
        """Devuelve el nivel instantáneo (0.0 a 1.0) del micrófono físico."""
        if not self.esta_activo() or self._silenciado:
            return 0.0
        return round(self._nivel_mic, 3)

    def establecer_silencio(self, silenciado: bool) -> bool:
        """Silencia o reactiva el micrófono físico sin cortar el TTS."""
        self._silenciado = bool(silenciado)
        if self._silenciado:
            self._nivel_mic = 0.0
            with self._mic_lock:
                self._cola_mic.clear()
                self._mic_residual = _VACIO_ESTEREO
        return self._silenciado

    def establecer_tap_dictado(
        self,
        callback: Callable[[np.ndarray, int], None] | None,
    ) -> None:
        """Registra un receptor temporal de audio crudo del micrófono para dictado."""
        with self._tap_lock:
            self._tap_dictado = callback

    def _callback_entrada(
        self,
        indata: np.ndarray,
        _frames: int,
        _time_info: Any,
        _status: Any,
    ) -> None:
        if indata is None or len(indata) == 0:
            self._nivel_mic = 0.0
            return
        datos = np.asarray(indata, dtype=np.float32)
        mono = datos[:, 0] if datos.ndim > 1 else datos
        with self._tap_lock:
            tap = self._tap_dictado
        if tap is not None:
            try:
                tap(mono.copy(), self._frecuencia_entrada)
            except Exception:  # noqa: BLE001
                pass
        if self._silenciado:
            self._nivel_mic = 0.0
            return
        rms = float(np.sqrt(np.mean(np.square(mono))))
        pico = float(np.max(np.abs(mono)))
        self._nivel_mic = min(1.0, max(rms * 4.5, pico * 0.9))
        estereo = _preparar_estereo(mono)
        if self._frecuencia_entrada != self._frecuencia_salida:
            estereo = _remuestrear(estereo, self._frecuencia_entrada, self._frecuencia_salida)
        if len(estereo) > 0:
            max_frames = max(_BLOQUE_FRAMES * 2, int(self._frecuencia_salida * 0.12))
            with self._mic_lock:
                self._cola_mic.append(estereo)
                total = sum(len(c) for c in self._cola_mic) + len(self._mic_residual)
                while total > max_frames and len(self._cola_mic) > 1:
                    descartado = self._cola_mic.popleft()
                    total -= len(descartado)

    def _extraer_trozo_mic(self, frames: int) -> np.ndarray | None:
        with self._mic_lock:
            if self._silenciado:
                self._cola_mic.clear()
                self._mic_residual = _VACIO_ESTEREO
                return None

            acumulado = [self._mic_residual] if len(self._mic_residual) > 0 else []
            total = len(self._mic_residual)
            self._mic_residual = _VACIO_ESTEREO

            while total < frames and self._cola_mic:
                trozo = self._cola_mic.popleft()
                acumulado.append(trozo)
                total += len(trozo)

            if total == 0:
                return None
            unido = acumulado[0] if len(acumulado) == 1 else np.concatenate(acumulado, axis=0)
            if len(unido) > frames:
                self._mic_residual = unido[frames:]
                return unido[:frames]
            return unido

    def mezclar_bloque(self, outdata: np.ndarray, frames: int) -> None:
        """Llena outdata con micrófono (si no está silenciado) + TTS activo."""
        outdata.fill(0)
        trozo_mic = self._extraer_trozo_mic(frames)
        if trozo_mic is not None and len(trozo_mic) > 0:
            n = min(frames, len(trozo_mic))
            outdata[:n] += trozo_mic[:n]

        evento_a_notificar: threading.Event | None = None
        with self._tts_lock:
            if self._tts_audio is not None:
                inicio = self._tts_pos
                fin = inicio + frames
                trozo_tts = self._tts_audio[inicio:fin]
                n = len(trozo_tts)
                vol_actual = (
                    self._tts_obtener_volumen()
                    if self._tts_obtener_volumen is not None
                    else self._tts_volumen
                )
                factor = calcular_factor_volumen(vol_actual)
                if n > 0 and factor > 0.0:
                    if factor == 1.0:
                        outdata[:n] += trozo_tts
                    else:
                        outdata[:n] += trozo_tts * factor
                self._tts_pos += n
                if self._tts_pos >= len(self._tts_audio):
                    self._tts_audio = None
                    self._tts_pos = 0
                    self._tts_obtener_volumen = None
                    evento_a_notificar = self._tts_evento
                    self._tts_evento = None

        np.clip(outdata, -1.0, 1.0, out=outdata)
        if evento_a_notificar is not None:
            evento_a_notificar.set()

    def _callback_salida(
        self,
        outdata: np.ndarray,
        frames: int,
        _time_info: Any,
        _status: Any,
    ) -> None:
        self.mezclar_bloque(outdata, frames)

    def iniciar(self, microfono_id: int, salida_id: int) -> None:
        """Abre los streams de captura (micrófono) y salida (VB-Cable)."""
        audio_sd = _obtener_sd()
        error_portaudio = getattr(audio_sd, "PortAudioError", RuntimeError)

        with self._estado_lock:
            if (
                self._activo
                and self._microfono_id == microfono_id
                and self._salida_id == salida_id
            ):
                return
            self._detener_sin_lock()

            hz_salida = _consultar_frecuencia(audio_sd, salida_id, defecto=48000)
            hz_entrada = hz_salida
            stream_out = None
            stream_in = None

            try:
                stream_out = audio_sd.OutputStream(
                    samplerate=hz_salida,
                    device=salida_id,
                    channels=2,
                    dtype="float32",
                    blocksize=_BLOQUE_FRAMES,
                    latency=_LATENCIA_STREAM,
                    callback=self._callback_salida,
                )
                try:
                    stream_in = audio_sd.InputStream(
                        samplerate=hz_entrada,
                        device=microfono_id,
                        channels=1,
                        dtype="float32",
                        blocksize=_BLOQUE_FRAMES,
                        latency=_LATENCIA_STREAM,
                        callback=self._callback_entrada,
                    )
                except error_portaudio:
                    hz_entrada = _consultar_frecuencia(audio_sd, microfono_id, defecto=48000)
                    stream_in = audio_sd.InputStream(
                        samplerate=hz_entrada,
                        device=microfono_id,
                        channels=1,
                        dtype="float32",
                        blocksize=_BLOQUE_FRAMES,
                        latency=_LATENCIA_STREAM,
                        callback=self._callback_entrada,
                    )

                self._frecuencia_salida = hz_salida
                self._frecuencia_entrada = hz_entrada
                self._microfono_id = microfono_id
                self._salida_id = salida_id
                stream_out.start()
                stream_in.start()
                self._stream_out = stream_out
                self._stream_in = stream_in
                self._activo = True
            except Exception as exc:  # noqa: BLE001
                for s in (stream_in, stream_out):
                    if s is not None:
                        try:
                            s.close()
                        except Exception:  # noqa: BLE001
                            pass
                raise ErrorReproduccion(
                    f"No se pudo iniciar el puente de micrófono: {exc}"
                ) from exc

    def _detener_sin_lock(self) -> None:
        self._activo = False
        self._nivel_mic = 0.0
        self._microfono_id = None
        self._salida_id = None
        for attr in ("_stream_in", "_stream_out"):
            stream = getattr(self, attr)
            setattr(self, attr, None)
            if stream is not None:
                try:
                    stream.stop()
                except Exception:  # noqa: BLE001
                    pass
                try:
                    stream.close()
                except Exception:  # noqa: BLE001
                    pass
        with self._mic_lock:
            self._cola_mic.clear()
            self._mic_residual = _VACIO_ESTEREO
        self.detener_tts()

    def detener(self) -> None:
        """Cierra los streams del puente de micrófono."""
        with self._estado_lock:
            self._detener_sin_lock()

    def detener_tts(self) -> None:
        """Interrumpe solo el audio TTS actual manteniendo vivo el micrófono."""
        with self._tts_lock:
            self._tts_audio = None
            self._tts_pos = 0
            self._tts_obtener_volumen = None
            if self._tts_evento is not None:
                self._tts_evento.set()
                self._tts_evento = None

    def reproducir_tts(
        self,
        muestras: np.ndarray,
        frecuencia: int,
        volumen: float = 1.0,
        evento_detener: threading.Event | None = None,
        obtener_volumen: Callable[[], float] | None = None,
    ) -> None:
        """Inyecta audio TTS en el stream de salida y bloquea hasta terminar."""
        if muestras is None or len(muestras) == 0:
            return
        datos = np.asarray(muestras, dtype=np.float32)
        estereo = _preparar_estereo(datos)
        if frecuencia != self._frecuencia_salida and self._frecuencia_salida > 0:
            estereo = _remuestrear(estereo, frecuencia, self._frecuencia_salida)

        evento = threading.Event()
        with self._tts_lock:
            self._tts_audio = estereo
            self._tts_pos = 0
            self._tts_volumen = max(0.0, min(2.0, float(volumen)))
            self._tts_obtener_volumen = obtener_volumen
            self._tts_evento = evento

        while not evento.is_set() and self.esta_activo():
            if evento_detener is not None and evento_detener.is_set():
                self.detener_tts()
                break
            evento.wait(0.03)
