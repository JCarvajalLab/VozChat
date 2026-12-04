"""Detección de dispositivos de audio y micrófono virtual VB-Cable."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

try:
    import sounddevice as sd
except Exception:  # noqa: BLE001
    sd = None  # type: ignore[assignment]


def _obtener_sd() -> Any:
    if sd is None:
        raise RuntimeError("PortAudio / sounddevice no está disponible en este entorno.")
    return sd


class VBCableNoEncontradoError(RuntimeError):
    """Se lanza cuando no se detecta el dispositivo CABLE Input de VB-Cable."""


@dataclass(frozen=True)
class DispositivoAudio:
    """Representa un dispositivo de salida de audio disponible."""

    indice: int
    nombre: str
    canales_salida: int
    frecuencia_defecto: float
    es_vb_cable: bool = False


def listar_dispositivos_salida(palabra_cable: str = "CABLE Input") -> list[DispositivoAudio]:
    """Lista todos los dispositivos con al menos un canal de salida."""
    brutos = _obtener_sd().query_devices()
    clave = palabra_cable.lower()
    resultado: list[DispositivoAudio] = []

    for idx, dev in enumerate(brutos):
        canales = int(dev.get("max_output_channels", 0))
        if canales <= 0:
            continue
        nombre = str(dev.get("name", f"Dispositivo {idx}"))
        frecuencia = float(dev.get("default_samplerate", 44100.0))
        resultado.append(
            DispositivoAudio(
                indice=idx,
                nombre=nombre,
                canales_salida=canales,
                frecuencia_defecto=frecuencia,
                es_vb_cable=clave in nombre.lower(),
            )
        )
    return resultado


def buscar_vb_cable(
    dispositivos: list[DispositivoAudio] | None = None,
    palabra_cable: str = "CABLE Input",
) -> DispositivoAudio | None:
    """Devuelve el dispositivo CABLE Input si está disponible, o None."""
    lista = (
        listar_dispositivos_salida(palabra_cable)
        if dispositivos is None
        else dispositivos
    )
    for dev in lista:
        if dev.es_vb_cable:
            return dev
    return None


def obtener_dispositivo_salida(
    selector: int | str | None = None,
    palabra_cable: str = "CABLE Input",
) -> DispositivoAudio:
    """Obtiene el dispositivo de salida pedido o busca VB-Cable por defecto."""
    dispositivos = listar_dispositivos_salida(palabra_cable)

    if selector is None:
        cable = buscar_vb_cable(dispositivos, palabra_cable)
        if cable is None:
            raise VBCableNoEncontradoError(
                "No se detectó 'CABLE Input' (VB-Cable). "
                "Instálalo desde https://vb-audio.com/Cable/ y reinicia Windows."
            )
        return cable

    if isinstance(selector, int):
        for dev in dispositivos:
            if dev.indice == selector:
                return dev
        raise ValueError(f"No existe un dispositivo de salida con índice {selector}.")

    texto = selector.strip().lower()
    for dev in dispositivos:
        if texto in dev.nombre.lower():
            return dev
    raise ValueError(f"No se encontró un dispositivo de salida que coincida con '{selector}'.")
