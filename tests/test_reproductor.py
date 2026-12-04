"""Pruebas unitarias para el reproductor PCM."""

import numpy as np
import pytest

from vozchat.audio import reproductor


def test_reproducir_pcm_envia_datos_a_sounddevice(monkeypatch):
    llamadas = []

    def fake_play(datos, samplerate, device):
        llamadas.append((datos.dtype, len(datos), samplerate, device))

    esperas = []
    monkeypatch.setattr(reproductor.sd, "play", fake_play)
    monkeypatch.setattr(reproductor.sd, "wait", lambda: esperas.append(True))

    muestras = np.zeros(100, dtype=np.float32)
    reproductor.reproducir_pcm(muestras, frecuencia=24000, dispositivo=2, bloquear=True)

    assert llamadas == [(np.float32, 100, 24000, 2)]
    assert esperas == [True]


def test_reproducir_pcm_rechaza_muestras_vacias():
    with pytest.raises(ValueError, match="muestras"):
        reproductor.reproducir_pcm(np.array([], dtype=np.float32), frecuencia=24000)


def test_reproducir_pcm_envuelve_error_portaudio(monkeypatch):
    def fake_play(*args, **kwargs):
        raise reproductor.sd.PortAudioError("dispositivo desconectado")

    monkeypatch.setattr(reproductor.sd, "play", fake_play)

    with pytest.raises(reproductor.ErrorReproduccion, match="No se pudo reproducir"):
        reproductor.reproducir_pcm(np.ones(10, dtype=np.float32), frecuencia=24000)
