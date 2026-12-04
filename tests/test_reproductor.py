"""Pruebas unitarias para el reproductor PCM."""

from types import SimpleNamespace

import numpy as np
import pytest

from vozchat.audio import reproductor


class _FakePortAudioError(Exception):
    pass


def test_reproducir_pcm_envia_datos_a_sounddevice(monkeypatch):
    llamadas = []

    def fake_play(datos, samplerate, device):
        llamadas.append((datos.dtype, len(datos), samplerate, device))

    esperas = []
    fake_sd = SimpleNamespace(
        play=fake_play,
        wait=lambda: esperas.append(True),
        PortAudioError=_FakePortAudioError,
    )
    monkeypatch.setattr(reproductor, "sd", fake_sd)

    muestras = np.zeros(100, dtype=np.float32)
    reproductor.reproducir_pcm(muestras, frecuencia=24000, dispositivo=2, bloquear=True)

    assert llamadas == [(np.float32, 100, 24000, 2)]
    assert esperas == [True]


def test_reproducir_pcm_rechaza_muestras_vacias():
    with pytest.raises(ValueError, match="muestras"):
        reproductor.reproducir_pcm(np.array([], dtype=np.float32), frecuencia=24000)


def test_reproducir_pcm_envuelve_error_portaudio(monkeypatch):
    def fake_play(*args, **kwargs):
        raise _FakePortAudioError("dispositivo desconectado")

    fake_sd = SimpleNamespace(
        play=fake_play,
        wait=lambda: None,
        PortAudioError=_FakePortAudioError,
    )
    monkeypatch.setattr(reproductor, "sd", fake_sd)

    with pytest.raises(reproductor.ErrorReproduccion, match="No se pudo reproducir"):
        reproductor.reproducir_pcm(np.ones(10, dtype=np.float32), frecuencia=24000)
