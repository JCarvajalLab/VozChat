"""Detección de dispositivos de audio y micrófono virtual VB-Cable."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

try:
    import sounddevice as sd
except Exception:  # noqa: BLE001
    sd = None  # type: ignore[assignment]

_WRAPPERS_SISTEMA = (
    "asignador de sonido microsoft",
    "controlador primario de sonido",
    "controlador primario de captura",
    "microsoft sound mapper",
    "primary sound driver",
    "primary sound capture",
)


def _obtener_sd() -> Any:
    if sd is None:
        raise RuntimeError("PortAudio / sounddevice no está disponible en este entorno.")
    return sd


def refrescar_dispositivos_audio() -> None:
    """Reinicia PortAudio para detectar dispositivos instalados o conectados en vivo."""
    if sd is None:
        return
    try:
        terminate = getattr(sd, "_terminate", None)
        initialize = getattr(sd, "_initialize", None)
        if callable(terminate) and callable(initialize):
            terminate()
            initialize()
    except Exception:  # noqa: BLE001
        pass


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
    es_virtual: bool = False
    es_predeterminado: bool = False
    canales_entrada: int = 0


def _indice_hostapi_directsound(audio_sd: Any) -> int | None:
    """Devuelve el índice de Windows DirectSound si está disponible."""
    query_apis = getattr(audio_sd, "query_hostapis", None)
    if query_apis is None:
        return None
    try:
        apis = query_apis()
    except Exception:  # noqa: BLE001
        return None
    for idx, api in enumerate(apis):
        if "directsound" in str(api.get("name", "")).lower():
            return idx
    return None


def _nombre_predeterminado(
    audio_sd: Any, brutos: list[dict[str, Any]], posicion: int
) -> str | None:
    """Obtiene el prefijo del nombre del dispositivo principal de Windows."""
    try:
        idx = int(audio_sd.default.device[posicion])
        if 0 <= idx < len(brutos):
            return str(brutos[idx].get("name", "")).strip().lower()
    except Exception:  # noqa: BLE001
        return None
    return None


def _listar_dispositivos(
    *,
    entrada: bool,
    palabra_cable: str,
    solo_principales: bool,
) -> list[DispositivoAudio]:
    audio_sd = _obtener_sd()
    brutos = list(audio_sd.query_devices())
    clave = palabra_cable.lower()
    directsound_idx = _indice_hostapi_directsound(audio_sd) if solo_principales else None
    prefijo_predeterminado = _nombre_predeterminado(
        audio_sd, brutos, 0 if entrada else 1
    )
    campo_canales = "max_input_channels" if entrada else "max_output_channels"
    prefijo_cable = "cable out" if entrada else "cable in"

    resultado: list[DispositivoAudio] = []
    nombres_vistos: set[str] = set()

    for idx, dev in enumerate(brutos):
        canales = int(dev.get(campo_canales, 0))
        if canales <= 0:
            continue
        if directsound_idx is not None and dev.get("hostapi") != directsound_idx:
            continue

        nombre = str(dev.get("name", f"Dispositivo {idx}")).strip()
        nombre_lower = nombre.lower()

        if solo_principales and any(w in nombre_lower for w in _WRAPPERS_SISTEMA):
            continue
        if solo_principales and nombre_lower in nombres_vistos:
            continue
        nombres_vistos.add(nombre_lower)

        es_cable = clave in nombre_lower
        es_virtual = (
            es_cable
            or ("vb-audio" in nombre_lower)
            or (prefijo_cable in nombre_lower)
        )
        es_predeterminado = bool(
            prefijo_predeterminado
            and (
                nombre_lower.startswith(prefijo_predeterminado)
                or prefijo_predeterminado.startswith(nombre_lower)
            )
        )

        frecuencia = float(dev.get("default_samplerate", 44100.0))
        resultado.append(
            DispositivoAudio(
                indice=idx,
                nombre=nombre,
                canales_salida=0 if entrada else canales,
                frecuencia_defecto=frecuencia,
                es_vb_cable=es_cable,
                es_virtual=es_virtual,
                es_predeterminado=es_predeterminado,
                canales_entrada=canales if entrada else 0,
            )
        )
    return resultado


def listar_dispositivos_salida(
    palabra_cable: str = "CABLE Input",
    solo_principales: bool = False,
) -> list[DispositivoAudio]:
    """Lista dispositivos con canales de salida; opcionalmente filtra a los principales."""
    return _listar_dispositivos(
        entrada=False, palabra_cable=palabra_cable, solo_principales=solo_principales
    )


def listar_dispositivos_entrada(
    palabra_cable: str = "CABLE Output",
    solo_principales: bool = False,
) -> list[DispositivoAudio]:
    """Lista dispositivos con canales de entrada (micrófonos); opcionalmente los principales."""
    return _listar_dispositivos(
        entrada=True, palabra_cable=palabra_cable, solo_principales=solo_principales
    )


def buscar_vb_cable(
    dispositivos: list[DispositivoAudio] | None = None,
    palabra_cable: str = "CABLE Input",
) -> DispositivoAudio | None:
    """Devuelve el dispositivo CABLE Input si está disponible, o None."""
    lista = (
        listar_dispositivos_salida(palabra_cable, solo_principales=True)
        if dispositivos is None
        else dispositivos
    )
    cables = [dev for dev in lista if dev.es_vb_cable]
    if not cables:
        return None
    return max(cables, key=lambda d: len(d.nombre))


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
