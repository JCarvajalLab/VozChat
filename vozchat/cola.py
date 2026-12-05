"""Cola secuencial de reproducción para evitar que los mensajes se pisen."""

from __future__ import annotations

import queue
import threading
from collections.abc import Callable
from dataclasses import dataclass

from vozchat.audio.reproductor import ErrorReproduccion, detener_reproduccion, reproducir_pcm
from vozchat.tts.edge import AudioGenerado


@dataclass(frozen=True)
class ElementoCola:
    """Elemento de audio encolado para reproducir en orden."""

    audio: AudioGenerado
    salida_id: int | None
    volumen: float
    monitor_id: int | None


class ColaMensajes:
    """Ejecuta reproducciones de audio en orden FIFO en un hilo dedicado."""

    def __init__(self, al_error: Callable[[Exception], None] | None = None) -> None:
        self._cola: queue.Queue[ElementoCola] = queue.Queue()
        self._al_error = al_error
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
        try:
            detener_reproduccion()
        except ErrorReproduccion:
            pass

    def _bucle(self) -> None:
        while True:
            elemento = self._cola.get()
            with self._lock:
                self._reproduciendo = True
            try:
                reproducir_pcm(
                    elemento.audio.muestras,
                    frecuencia=elemento.audio.frecuencia,
                    dispositivo=elemento.salida_id,
                    bloquear=True,
                    volumen=elemento.volumen,
                    dispositivo_monitor=elemento.monitor_id,
                )
            except Exception as exc:  # noqa: BLE001
                if self._al_error is not None:
                    self._al_error(exc)
            finally:
                with self._lock:
                    self._reproduciendo = False
                self._cola.task_done()
