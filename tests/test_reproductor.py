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


def test_detener_reproduccion_usa_evento_sin_sd_stop(monkeypatch):
    stop_llamado = []
    streams = []

    class FakeStream:
        def __init__(self, **kwargs):
            streams.append(kwargs)
            self.finished_callback = kwargs.get("finished_callback")

        def __enter__(self):
            reproductor.detener_reproduccion()
            return self

        def __exit__(self, *args):
            return False

    fake_sd = SimpleNamespace(
        OutputStream=FakeStream,
        query_devices=lambda _dev: {"default_samplerate": 24000},
        stop=lambda: stop_llamado.append(True),
        PortAudioError=_FakePortAudioError,
    )
    monkeypatch.setattr(reproductor, "sd", fake_sd)

    reproductor.reproducir_pcm(np.ones(10, dtype=np.float32), frecuencia=24000, dispositivo=2)

    assert len(streams) == 1
    assert stop_llamado == []
    assert reproductor._EVENTO_DETENER.is_set() is True


def test_normalizar_audio_y_aplicar_volumen_perceptual():
    bajo = np.ones(200, dtype=np.float32) * 0.04
    alto = np.ones(200, dtype=np.float32) * 0.40
    norm_bajo = reproductor.normalizar_audio(bajo, objetivo_rms=0.14)
    norm_alto = reproductor.normalizar_audio(alto, objetivo_rms=0.14)

    assert np.isclose(float(np.mean(norm_bajo)), 0.14, atol=0.01)
    assert np.isclose(float(np.mean(norm_alto)), 0.14, atol=0.01)

    al_50 = reproductor.aplicar_volumen(norm_alto, volumen=0.5)
    assert float(np.mean(al_50)) < 0.06
    assert float(np.max(np.abs(reproductor.aplicar_volumen(norm_alto, volumen=0.0)))) == 0.0


def test_reproducir_pcm_aplica_volumen_en_vivo_por_bloque(monkeypatch):
    bloques = []
    volumen_actual = {"valor": 1.0}

    class FakeStream:
        def __init__(self, **kwargs):
            self.callback = kwargs["callback"]
            self.finished_callback = kwargs["finished_callback"]

        def __enter__(self):
            bloque1 = np.zeros((4, 2), dtype=np.float32)
            self.callback(bloque1, 4, None, None)
            bloques.append(bloque1.copy())

            volumen_actual["valor"] = 0.0
            bloque2 = np.zeros((4, 2), dtype=np.float32)
            self.callback(bloque2, 4, None, None)
            bloques.append(bloque2.copy())

            volumen_actual["valor"] = 0.5
            bloque3 = np.zeros((4, 2), dtype=np.float32)
            try:
                self.callback(bloque3, 4, None, None)
            except StopIteration:
                pass
            bloques.append(bloque3.copy())
            self.finished_callback()
            return self

        def __exit__(self, *args):
            return False

    fake_sd = SimpleNamespace(
        OutputStream=FakeStream,
        CallbackStop=StopIteration,
        query_devices=lambda _dev: {"default_samplerate": 24000},
        PortAudioError=_FakePortAudioError,
    )
    monkeypatch.setattr(reproductor, "sd", fake_sd)

    muestras = np.ones(10, dtype=np.float32) * 0.5
    reproductor.reproducir_pcm(
        muestras,
        frecuencia=24000,
        dispositivo=2,
        obtener_volumen=lambda: volumen_actual["valor"],
    )

    assert np.allclose(bloques[0], 0.5)
    assert np.allclose(bloques[1], 0.0)
    assert np.allclose(bloques[2][:2], 0.5 * (0.5 ** 1.7), atol=1e-4)
    assert np.allclose(bloques[2][2:], 0.0)
