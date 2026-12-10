"""Cola secuencial de reproducción para evitar que los mensajes se pisen."""

from __future__ import annotations

import queue
import threading
from collections.abc import Callable
from dataclasses import dataclass

from typing import TYPE_CHECKING

from vozchat.audio.reproductor import (
    _EVENTO_DETENER,
    ErrorReproduccion,
    _obtener_sd,
    _reproducir_en_stream,
    detener_reproduccion,
    reproducir_pcm,
)
from vozchat.tts.edge import AudioGenerado

if TYPE_CHECKING:
    from vozchat.audio.mezclador import MezcladorMicrofono


@dataclass(frozen=True)
class ElementoCola:
    """Elemento de audio encolado para reproducir en orden."""

    audio: AudioGenerado
    salida_id: int | None
    volumen: float
    monitor_id: int | None


class ColaMensajes:
    """Ejecuta reproducciones de audio en orden FIFO en un hilo dedicado."""

    def __init__(
        self,
        al_error: Callable[[Exception], None] | None = None,
        mezclador: MezcladorMicrofono | None = None,
        obtener_volumen: Callable[[], float] | None = None,
    ) -> None:
        self._cola: queue.Queue[ElementoCola] = queue.Queue()
        self._al_error = al_error
        self._mezclador = mezclador
        self._obtener_volumen = obtener_volumen
        self._lock = threading.Lock()
        self._reproduciendo = False
        self._hilo = threading.Thread(target=self._bucle, daemon=True)
        self._hilo.start()

    def encolar(self, elemento: ElementoCola) -> int:
        """Agrega un audio a la cola y devuelve el total pendiente."""
        self._cola.put(elemento)
        return self.pendientes()

    def pendientes(self) -> int:
        """Cantidad de mensajes esperando en cola (sin contar el actual)."""
        return self._cola.qsize()

    def esta_reproduciendo(self) -> bool:
        """Indica si hay un audio reproduciéndose actualmente."""
        with self._lock:
            return self._reproduciendo

    def limpiar_y_detener(self) -> None:
        """Vacía los mensajes en espera y detiene el audio en curso."""
        while True:
            try:
                self._cola.get_nowait()
                self._cola.task_done()
            except queue.Empty:
                break
        if self._mezclador is not None:
            self._mezclador.detener_tts()
        try:
            detener_reproduccion()
        except ErrorReproduccion:
            pass

    def _reproducir_elemento(self, elemento: ElementoCola) -> None:
        if self._mezclador is not None and self._mezclador.esta_activo():
            _EVENTO_DETENER.clear()
            hilo_monitor: threading.Thread | None = None
            errores: list[Exception] = []
            if (
                elemento.monitor_id is not None
                and elemento.monitor_id != elemento.salida_id
            ):
                audio_sd = _obtener_sd()
                lector_vol = self._obtener_volumen or (lambda: elemento.volumen)

                def _mon() -> None:
                    try:
                        _reproducir_en_stream(
                            audio_sd,
                            elemento.audio.muestras,
                            elemento.audio.frecuencia,
                            elemento.monitor_id,
                            _EVENTO_DETENER,
                            obtener_volumen=lector_vol,
                        )
                    except Exception as exc:  # noqa: BLE001
                        errores.append(exc)

                hilo_monitor = threading.Thread(target=_mon, daemon=True)
                hilo_monitor.start()

            self._mezclador.reproducir_tts(
                elemento.audio.muestras,
                elemento.audio.frecuencia,
                volumen=elemento.volumen,
                evento_detener=_EVENTO_DETENER,
                obtener_volumen=self._obtener_volumen,
            )
            if hilo_monitor is not None:
                hilo_monitor.join()
            if errores:
                raise errores[0]
            return

        reproducir_pcm(
            elemento.audio.muestras,
            frecuencia=elemento.audio.frecuencia,
            dispositivo=elemento.salida_id,
            bloquear=True,
            volumen=elemento.volumen,
            dispositivo_monitor=elemento.monitor_id,
            obtener_volumen=self._obtener_volumen,
        )

    def _bucle(self) -> None:
        while True:
            elemento = self._cola.get()
            with self._lock:
                self._reproduciendo = True
            try:
                self._reproducir_elemento(elemento)
            except Exception as exc:  # noqa: BLE001
                if self._al_error is not None:
                    self._al_error(exc)
            finally:
                with self._lock:
                    self._reproduciendo = False
                self._cola.task_done()
