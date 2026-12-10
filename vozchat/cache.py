"""Caché en memoria y disco para frases sintetizadas en VozChat."""

from __future__ import annotations

import hashlib
from collections import OrderedDict
from pathlib import Path

import numpy as np

from vozchat.tts.edge import AudioGenerado


class CacheAudio:
    """Almacena audio PCM generado para reproducir frases repetidas al instante."""

    def __init__(
        self,
        habilitada: bool = True,
        max_memoria: int = 64,
        directorio: Path | None = None,
    ) -> None:
        self.habilitada = habilitada
        self.max_memoria = max(1, max_memoria)
        self.directorio = directorio
        self._memoria: OrderedDict[str, AudioGenerado] = OrderedDict()

    @staticmethod
    def construir_clave(motor: str, voz: str, velocidad: float, texto: str) -> str:
        """Genera una clave SHA-256 determinista para una frase y sus parámetros."""
        crudo = f"{motor}|{voz}|{velocidad:.2f}|{texto}".encode("utf-8")
        return hashlib.sha256(crudo).hexdigest()

    def obtener(self, clave: str) -> AudioGenerado | None:
        """Recupera audio desde memoria o disco si existe."""
        if not self.habilitada:
            return None

        if clave in self._memoria:
            self._memoria.move_to_end(clave)
            return self._memoria[clave]

        if self.directorio is not None:
            archivo = self.directorio / f"{clave}.npz"
            if archivo.exists():
                try:
                    with np.load(archivo, allow_pickle=False) as datos:
                        audio = AudioGenerado(
                            muestras=np.array(datos["muestras"], dtype=np.float32),
                            frecuencia=int(datos["frecuencia"]),
                        )
                    self._guardar_memoria(clave, audio)
                    return audio
                except Exception:  # noqa: BLE001
                    return None
        return None

    def guardar(self, clave: str, audio: AudioGenerado) -> None:
        """Guarda audio en memoria y opcionalmente en disco."""
        if not self.habilitada:
            return
        self._guardar_memoria(clave, audio)

        if self.directorio is not None:
            try:
                self.directorio.mkdir(parents=True, exist_ok=True)
                np.savez(
                    self.directorio / f"{clave}.npz",
                    muestras=audio.muestras,
                    frecuencia=np.array(audio.frecuencia, dtype=np.int32),
                )
            except Exception:  # noqa: BLE001
                pass

    def _guardar_memoria(self, clave: str, audio: AudioGenerado) -> None:
        self._memoria[clave] = audio
        self._memoria.move_to_end(clave)
        while len(self._memoria) > self.max_memoria:
            self._memoria.popitem(last=False)

    def limpiar(self) -> None:
        """Vacía la caché en memoria."""
        self._memoria.clear()

    def limpiar_todo(self) -> int:
        """Vacía la caché en memoria y elimina los archivos .npz en disco."""
        self._memoria.clear()
        eliminados = 0
        if self.directorio is not None and self.directorio.exists():
            for archivo in self.directorio.glob("*.npz"):
                try:
                    archivo.unlink()
                    eliminados += 1
                except Exception:  # noqa: BLE001
                    pass
        return eliminados
