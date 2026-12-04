"""Configuración y validación de entradas para VozChat."""

from __future__ import annotations

import os
import re
import time
from collections import deque
from dataclasses import dataclass

_CONTROL_CHARS_RE = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]")


def _leer_entero_env(nombre: str, defecto: int, minimo: int = 1) -> int:
    """Lee un entero positivo desde variable de entorno con respaldo seguro."""
    valor = os.getenv(nombre)
    if valor is None:
        return defecto
    try:
        numero = int(valor)
    except ValueError:
        return defecto
    return numero if numero >= minimo else defecto


@dataclass(frozen=True)
class Configuracion:
    """Parámetros de ejecución de VozChat."""

    max_text_length: int = 500
    rate_limit_per_sec: int = 3
    default_voice: str = "es-MX-DaliaNeural"
    cable_keyword: str = "CABLE Input"

    @classmethod
    def desde_entorno(cls) -> Configuracion:
        """Construye la configuración leyendo variables de entorno locales."""
        return cls(
            max_text_length=_leer_entero_env("VOZCHAT_MAX_TEXT_LENGTH", 500),
            rate_limit_per_sec=_leer_entero_env("VOZCHAT_RATE_LIMIT_PER_SEC", 3),
            default_voice=os.getenv("VOZCHAT_DEFAULT_VOICE", "es-MX-DaliaNeural"),
        )


def validar_texto(texto: str, max_length: int = 500) -> str:
    """Valida y normaliza el texto ingresado por el usuario.

    Rechaza entradas vacías, no textuales o que excedan el máximo permitido,
    y elimina caracteres de control peligrosos.
    """
    if not isinstance(texto, str):
        raise ValueError("El texto debe ser una cadena de caracteres.")

    limpio = _CONTROL_CHARS_RE.sub("", texto).strip()
    if not limpio:
        raise ValueError("El texto no puede estar vacío.")

    if len(limpio) > max_length:
        raise ValueError(
            f"El texto supera el máximo permitido ({len(limpio)}/{max_length} caracteres)."
        )

    return limpio


class LimitadorTasa:
    """Limitador simple por ventana deslizante de 1 segundo."""

    def __init__(self, max_por_segundo: int = 3) -> None:
        if max_por_segundo < 1:
            raise ValueError("max_por_segundo debe ser al menos 1.")
        self.max_por_segundo = max_por_segundo
        self._marcas: deque[float] = deque()

    def permitir(self, ahora: float | None = None) -> bool:
        """Devuelve True si la solicitud entra dentro del límite por segundo."""
        instante = time.monotonic() if ahora is None else ahora
        while self._marcas and instante - self._marcas[0] >= 1.0:
            self._marcas.popleft()
        if len(self._marcas) >= self.max_por_segundo:
            return False
        self._marcas.append(instante)
        return True
