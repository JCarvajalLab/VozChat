"""Pruebas unitarias para el motor Edge TTS con mocks sin red."""

from types import SimpleNamespace

import numpy as np
import pytest

from vozchat.tts import edge


def test_decodificar_mp3_convierte_a_float32(monkeypatch):
    crudo = np.array([0.1, -0.2, 0.3, -0.4], dtype=np.float32).tobytes()
    falso = SimpleNamespace(samples=crudo, nchannels=1, sample_rate=24000)
    monkeypatch.setattr(edge.miniaudio, "decode", lambda data, output_format: falso)

    audio = edge.decodificar_mp3(b"fake-mp3")
    assert audio.frecuencia == 24000
    assert audio.muestras.dtype == np.float32
    assert len(audio.muestras) == 4


def test_decodificar_mp3_vacio_lanza_error():
    with pytest.raises(edge.ErrorTTS, match="No se recibieron"):
        edge.decodificar_mp3(b"")


def test_sintetizar_pcm_usa_communicate_y_decodifica(monkeypatch):
    class FakeCommunicate:
        def __init__(self, text, voice, rate="+0%"):
            self.text = text
            self.voice = voice
            self.rate = rate

        async def stream(self):
            yield {"type": "audio", "data": b"part1"}
            yield {"type": "WordBoundary", "data": None}
            yield {"type": "audio", "data": b"part2"}

    monkeypatch.setattr(edge.edge_tts, "Communicate", FakeCommunicate)
    monkeypatch.setattr(
        edge,
        "decodificar_mp3",
        lambda b: edge.AudioGenerado(muestras=np.ones(8, dtype=np.float32), frecuencia=24000),
    )

    resultado = edge.sintetizar_pcm("Hola mundo", voz="es-MX-DaliaNeural")
    assert resultado.frecuencia == 24000
    assert len(resultado.muestras) == 8
