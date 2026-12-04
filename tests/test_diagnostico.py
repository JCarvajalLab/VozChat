"""Pruebas unitarias para el Panel de estado (diagnóstico)."""

from vozchat.audio.dispositivos import DispositivoAudio
from vozchat.diagnostico import ejecutar_diagnostico


def _lista_con_cable():
    return [
        DispositivoAudio(1, "Audífonos", 2, 48000.0, es_vb_cable=False),
        DispositivoAudio(2, "CABLE Input (VB-Audio)", 2, 44100.0, es_vb_cable=True),
    ]


def test_diagnostico_todo_verde():
    res = ejecutar_diagnostico(
        dispositivo_salida_id=2,
        dispositivo_monitor_id=1,
        edge_tts_ok=True,
        dispositivos=_lista_con_cable(),
    )
    estados = {item["id"]: item["estado"] for item in res["items"]}

    assert res["ok"] is True
    assert res["tiene_criticos"] is False
    assert estados["vb_cable"] == "verde"
    assert estados["salida"] == "verde"
    assert estados["motor_tts"] == "verde"
    assert estados["escucharme"] == "verde"


def test_diagnostico_sin_vb_cable_marca_critico():
    solo_audifonos = [DispositivoAudio(1, "Audífonos", 2, 48000.0, es_vb_cable=False)]
    res = ejecutar_diagnostico(
        dispositivo_salida_id=1,
        dispositivo_monitor_id=None,
        edge_tts_ok=True,
        dispositivos=solo_audifonos,
    )
    estados = {item["id"]: item["estado"] for item in res["items"]}

    assert res["ok"] is False
    assert res["tiene_criticos"] is True
    assert estados["vb_cable"] == "rojo"


def test_diagnostico_salida_alternativa_marca_amarillo():
    res = ejecutar_diagnostico(
        dispositivo_salida_id=1,
        dispositivo_monitor_id=None,
        edge_tts_ok=True,
        dispositivos=_lista_con_cable(),
    )
    salida = next(item for item in res["items"] if item["id"] == "salida")
    assert salida["estado"] == "amarillo"
    assert salida["accion"] == "usar_cable_input"
