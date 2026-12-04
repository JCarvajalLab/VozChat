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


async def sintetizar_mp3_async(texto: str, voz: str = "es-MX-DaliaNeural") -> bytes:
    """Genera audio MP3 en memoria usando Edge TTS."""
    if not texto or not texto.strip():
        raise ValueError("El texto para sintetizar no puede estar vacío.")

    try:
        comunicador = edge_tts.Communicate(texto, voice=voz)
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


def sintetizar_pcm(texto: str, voz: str = "es-MX-DaliaNeural") -> AudioGenerado:
    """Sintetiza texto con Edge TTS y devuelve audio PCM decodificado."""
    mp3_bytes = asyncio.run(sintetizar_mp3_async(texto, voz=voz))
    return decodificar_mp3(mp3_bytes)


async def listar_voces_espanol_async() -> list[dict[str, str]]:
    """Lista las voces en español disponibles en Edge TTS."""
    voces = await edge_tts.list_voices()
    resultado: list[dict[str, str]] = []
    for voz in voces:
        idioma = str(voz.get("Locale", ""))
        if idioma.lower().startswith("es-"):
            resultado.append(
                {
                    "nombre": str(voz.get("ShortName", "")),
                    "genero": str(voz.get("Gender", "")),
                    "idioma": idioma,
                }
            )
    return sorted(resultado, key=lambda item: item["nombre"])


def listar_voces_espanol() -> list[dict[str, str]]:
    """Versión síncrona para listar voces en español de Edge TTS."""
    return asyncio.run(listar_voces_espanol_async())
