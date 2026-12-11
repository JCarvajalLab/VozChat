"""Motor TTS online usando edge-tts y decodificación en memoria con miniaudio."""

from __future__ import annotations

import asyncio
from dataclasses import dataclass

import edge_tts
import miniaudio
import numpy as np


class ErrorTTS(RuntimeError):
    """Error al sintetizar o decodificar voz."""


@dataclass(frozen=True)
class AudioGenerado:
    """Audio PCM decodificado listo para reproducir."""

    muestras: np.ndarray
    frecuencia: int


def formatear_velocidad_edge(velocidad: float) -> str:
    """Convierte un multiplicador (0.5 a 2.0) al formato '+XX%'/'-XX%' de Edge TTS."""
    acotada = max(0.5, min(2.0, float(velocidad)))
    porcentaje = round((acotada - 1.0) * 100)
    return f"{porcentaje:+d}%"


def decodificar_mp3(audio_bytes: bytes) -> AudioGenerado:
    """Decodifica bytes MP3 a un arreglo NumPy float32."""
    if not audio_bytes:
        raise ErrorTTS("No se recibieron datos de audio para decodificar.")

    try:
        decodificado = miniaudio.decode(
            audio_bytes,
            output_format=miniaudio.SampleFormat.FLOAT32,
        )
    except Exception as exc:  # noqa: BLE001
        raise ErrorTTS(f"No se pudo decodificar el audio MP3: {exc}") from exc

    muestras = np.frombuffer(decodificado.samples, dtype=np.float32)
    if decodificado.nchannels > 1:
        muestras = muestras.reshape(-1, decodificado.nchannels)

    return AudioGenerado(muestras=muestras, frecuencia=int(decodificado.sample_rate))


async def sintetizar_mp3_async(
    texto: str,
    voz: str = "es-MX-DaliaNeural",
    velocidad: float = 1.0,
) -> bytes:
    """Genera audio MP3 en memoria usando Edge TTS."""
    if not texto or not texto.strip():
        raise ValueError("El texto para sintetizar no puede estar vacío.")

    rate = formatear_velocidad_edge(velocidad)
    try:
        comunicador = edge_tts.Communicate(texto, voice=voz, rate=rate)
        fragmentos: list[bytes] = []
        async for evento in comunicador.stream():
            if evento.get("type") == "audio":
                datos = evento.get("data")
                if datos:
                    fragmentos.append(datos)
    except Exception as exc:  # noqa: BLE001
        raise ErrorTTS(f"Error al sintetizar con Edge TTS: {exc}") from exc

    audio = b"".join(fragmentos)
    if not audio:
        raise ErrorTTS("Edge TTS no devolvió audio para el texto indicado.")
    return audio


def sintetizar_pcm(
    texto: str,
    voz: str = "es-MX-DaliaNeural",
    velocidad: float = 1.0,
) -> AudioGenerado:
    """Sintetiza texto con Edge TTS y devuelve audio PCM decodificado."""
    mp3_bytes = asyncio.run(sintetizar_mp3_async(texto, voz=voz, velocidad=velocidad))
    return decodificar_mp3(mp3_bytes)


def filtrar_voces(
    voces: list[dict[str, object]],
    filtro: str = "es",
) -> list[dict[str, object]]:
    """Filtra un catálogo de voces de Edge TTS por idioma, multilingual o todas."""
    clave = (filtro or "es").strip().lower()
    if clave in ("todos", "all"):
        return list(voces)
    if clave == "multilingual":
        return [v for v in voces if bool(v.get("multilingue"))]
    prefijo = f"{clave}-"
    return [v for v in voces if str(v.get("idioma", "")).lower().startswith(prefijo)]


async def listar_voces_async(filtro: str = "es") -> list[dict[str, object]]:
    """Lista las voces disponibles en Edge TTS según el filtro indicado."""
    voces = await edge_tts.list_voices()
    catalogo: list[dict[str, object]] = []
    for voz in voces:
        nombre = str(voz.get("ShortName", ""))
        idioma = str(voz.get("Locale", ""))
        catalogo.append(
            {
                "nombre": nombre,
                "genero": str(voz.get("Gender", "")),
                "idioma": idioma,
                "multilingue": "multilingual" in nombre.lower(),
            }
        )
    filtradas = filtrar_voces(catalogo, filtro=filtro)
    return sorted(filtradas, key=lambda item: str(item["nombre"]))


async def listar_voces_espanol_async() -> list[dict[str, object]]:
    """Lista las voces en español disponibles en Edge TTS."""
    return await listar_voces_async(filtro="es")


def listar_voces_espanol() -> list[dict[str, object]]:
    """Versión síncrona para listar voces en español de Edge TTS."""
    return asyncio.run(listar_voces_espanol_async())


async def verificar_edge_tts_async(timeout: float = 4.0) -> bool:
    """Comprueba si Edge TTS responde correctamente."""
    try:
        voces = await asyncio.wait_for(edge_tts.list_voices(), timeout=timeout)
        return len(voces) > 0
    except Exception:  # noqa: BLE001
        return False
