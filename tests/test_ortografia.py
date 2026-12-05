"""Pruebas para el corrector ortográfico nativo y el endpoint /api/ortografia."""

import sys

import pytest

from tests.test_servidor import _crear_cliente
from vozchat import servidor
from vozchat.ortografia import sugerir_correcciones


@pytest.mark.skipif(
    sys.platform != "win32",
    reason="Corrector nativo disponible en Windows",
)
def test_sugerir_correcciones_sin_falsos_positivos_cotidianos():
    sugs = sugerir_correcciones("Buenas tardes, quiero hablar, vamos ahora")
    assert sugs == []


@pytest.mark.skipif(
    sys.platform != "win32",
    reason="Corrector nativo disponible en Windows",
)
def test_sugerir_correcciones_devuelve_rangos_exactos():
    texto = "Tambien estube provando la cancion"
    sugs = sugerir_correcciones(texto)
    por_original = {s["original"]: s["sugerencia"] for s in sugs}
    assert por_original == {
        "Tambien": "También",
        "estube": "estuve",
        "provando": "probando",
        "cancion": "canción",
    }
    for sug in sugs:
        assert texto[sug["inicio"] : sug["fin"]] == sug["original"]


@pytest.mark.skipif(
    sys.platform != "win32",
    reason="Corrector nativo disponible en Windows",
)
def test_sugerir_correcciones_ignora_jerga_y_siglas():
    sugs = sugerir_correcciones("gg xd jaja RVC discord ok")
    assert sugs == []


def test_endpoint_ortografia_con_y_sin_token(monkeypatch, tmp_path):
    monkeypatch.setattr(
        servidor,
        "sugerir_correcciones",
        lambda texto: [
            {
                "original": "Tambien",
                "sugerencia": "También",
                "inicio": 0,
                "fin": 7,
            }
        ],
    )
    client, estado = _crear_cliente(monkeypatch, tmp_path=tmp_path)

    sin_token = client.post("/api/ortografia", json={"texto": "Tambien"})
    assert sin_token.status_code == 401

    con_token = client.post(
        "/api/ortografia",
        json={"texto": "Tambien gg"},
        headers={"X-VozChat-Token": estado.token},
    )
    assert con_token.status_code == 200
    datos = con_token.json()
    assert datos["sugerencias"] == [
        {
            "original": "Tambien",
            "sugerencia": "También",
            "inicio": 0,
            "fin": 7,
        }
    ]
