"""Pruebas unitarias para detección de dispositivos y VB-Cable."""

from types import SimpleNamespace

import pytest

from vozchat.audio import dispositivos


def _dispositivos_simulados():
    return [
        {"name": "Micrófono Real", "max_output_channels": 0, "default_samplerate": 48000.0},
        {"name": "Altavoces (Realtek)", "max_output_channels": 2, "default_samplerate": 48000.0},
        {"name": "CABLE Input (VB-Audio Virtual Cable)", "max_output_channels": 2, "default_samplerate": 44100.0},
    ]


def test_listar_dispositivos_filtra_solo_salida_y_detecta_vb_cable(monkeypatch):
    monkeypatch.setattr(dispositivos, "sd", SimpleNamespace(query_devices=_dispositivos_simulados))
    lista = dispositivos.listar_dispositivos_salida()

    assert len(lista) == 2
    assert lista[0].nombre == "Altavoces (Realtek)"
    assert lista[0].es_vb_cable is False
    assert lista[1].nombre.startswith("CABLE Input")
    assert lista[1].es_vb_cable is True


def test_obtener_dispositivo_salida_por_defecto_elige_vb_cable(monkeypatch):
    monkeypatch.setattr(dispositivos, "sd", SimpleNamespace(query_devices=_dispositivos_simulados))
    dev = dispositivos.obtener_dispositivo_salida()

    assert dev.indice == 2
    assert dev.es_vb_cable is True


def test_obtener_dispositivo_salida_sin_vb_cable_lanza_error(monkeypatch):
    solo_altavoces = [
        {"name": "Altavoces (Realtek)", "max_output_channels": 2, "default_samplerate": 48000.0}
    ]
    monkeypatch.setattr(dispositivos, "sd", SimpleNamespace(query_devices=lambda: solo_altavoces))

    with pytest.raises(dispositivos.VBCableNoEncontradoError, match="CABLE Input"):
        dispositivos.obtener_dispositivo_salida()


def test_obtener_dispositivo_por_indice_y_nombre(monkeypatch):
    monkeypatch.setattr(dispositivos, "sd", SimpleNamespace(query_devices=_dispositivos_simulados))

    por_indice = dispositivos.obtener_dispositivo_salida(1)
    por_nombre = dispositivos.obtener_dispositivo_salida("Realtek")
    assert por_indice.indice == 1
    assert por_nombre.indice == 1


def test_listar_dispositivos_solo_principales_filtra_wrappers_y_duplicados(monkeypatch):
    brutos = [
        {"name": "Controlador primario de sonido", "hostapi": 1, "max_output_channels": 2, "default_samplerate": 44100.0},
        {"name": "Audífonos MME", "hostapi": 0, "max_output_channels": 2, "default_samplerate": 44100.0},
        {"name": "Audífonos PC", "hostapi": 1, "max_output_channels": 2, "default_samplerate": 48000.0},
        {"name": "CABLE In 16ch (VB-Audio Virtual Cable)", "hostapi": 1, "max_output_channels": 16, "default_samplerate": 44100.0},
        {"name": "CABLE Input (VB-Audio Virtual Cable)", "hostapi": 1, "max_output_channels": 16, "default_samplerate": 44100.0},
    ]
    fake_sd = SimpleNamespace(
        query_devices=lambda: brutos,
        query_hostapis=lambda: [{"name": "MME"}, {"name": "Windows DirectSound"}],
        default=SimpleNamespace(device=(0, 2)),
    )
    monkeypatch.setattr(dispositivos, "sd", fake_sd)

    lista = dispositivos.listar_dispositivos_salida(solo_principales=True)
    nombres = [d.nombre for d in lista]

    assert "Controlador primario de sonido" not in nombres
    assert "Audífonos MME" not in nombres
    assert nombres == [
        "Audífonos PC",
        "CABLE In 16ch (VB-Audio Virtual Cable)",
        "CABLE Input (VB-Audio Virtual Cable)",
    ]
    assert lista[0].es_predeterminado is True
    assert lista[1].es_virtual is True
    assert lista[2].es_vb_cable is True
