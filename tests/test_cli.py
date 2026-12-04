"""Pruebas unitarias para el CLI de VozChat v0.1."""

import numpy as np

from vozchat import __main__ as cli
from vozchat.audio.dispositivos import DispositivoAudio, VBCableNoEncontradoError
from vozchat.tts.edge import AudioGenerado


def test_cli_texto_unico_reproduce_en_vb_cable(monkeypatch, capsys):
    cable = DispositivoAudio(
        indice=3,
        nombre="CABLE Input (VB-Audio)",
        canales_salida=2,
        frecuencia_defecto=44100.0,
        es_vb_cable=True,
    )
    reproducidos = []

    monkeypatch.setattr(cli, "obtener_dispositivo_salida", lambda *a, **kw: cable)
    monkeypatch.setattr(
        cli,
        "sintetizar_pcm",
        lambda texto, voz: AudioGenerado(np.ones(5, dtype=np.float32), 24000),
    )
    monkeypatch.setattr(
        cli,
        "reproducir_pcm",
        lambda muestras, frecuencia, dispositivo, bloquear=True: reproducidos.append(
            (dispositivo, frecuencia, len(muestras))
        ),
    )

    codigo = cli.main(["--texto", "Hola equipo"])
    salida = capsys.readouterr().out

    assert codigo == 0
    assert reproducidos == [(3, 24000, 5)]
    assert "CABLE Input" in salida


def test_cli_sin_vb_cable_devuelve_codigo_1(monkeypatch, capsys):
    def lanzar_error(*args, **kwargs):
        raise VBCableNoEncontradoError("No se detectó 'CABLE Input'")

    monkeypatch.setattr(cli, "obtener_dispositivo_salida", lanzar_error)

    codigo = cli.main(["--probar"])
    err = capsys.readouterr().err

    assert codigo == 1
    assert "CABLE Input" in err
