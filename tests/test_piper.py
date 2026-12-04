"""Pruebas unitarias para el motor offline Piper."""

from types import SimpleNamespace

import numpy as np
import pytest

from vozchat.tts import piper
from vozchat.tts.edge import ErrorTTS


def test_buscar_modelos_piper_y_sintesis_con_mock(monkeypatch, tmp_path):
    modelo = tmp_path / "es_ES-davefx-medium.onnx"
    modelo.write_bytes(b"onnx-simulado")

    encontrados = piper.buscar_modelos_piper([tmp_path])
    assert encontrados == [modelo]

    class FakeVoice:
        def synthesize(self, texto, syn_config=None):
            yield SimpleNamespace(
                audio_float_array=np.array([0.1, -0.1], dtype=np.float32),
                sample_rate=22050,
            )

    monkeypatch.setattr(
        piper,
        "piper_tts",
        SimpleNamespace(
            PiperVoice=SimpleNamespace(load=lambda p: FakeVoice()),
            SynthesisConfig=lambda length_scale=1.0: SimpleNamespace(length_scale=length_scale),
        ),
    )
    piper._CACHE_VOCES.clear()

    audio = piper.sintetizar_piper_pcm("Hola offline", velocidad=1.25, directorios=[tmp_path])
    assert audio.frecuencia == 22050
    assert len(audio.muestras) == 2


def test_sintetizar_piper_sin_modelos_lanza_error(tmp_path):
    with pytest.raises(ErrorTTS, match="No se encontró ningún modelo Piper"):
        piper.sintetizar_piper_pcm("Hola", directorios=[tmp_path])
