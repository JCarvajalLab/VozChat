"""Pruebas unitarias y de integración para síntesis Zero-Shot XTTS-v2."""

import numpy as np

from tests.test_servidor import _crear_cliente
from vozchat import servidor
from vozchat.tts import xtts
from vozchat.tts.edge import AudioGenerado


def test_buscar_voces_xtts_detecta_wav_y_mp3(tmp_path):
    (tmp_path / "homero_ref.wav").write_bytes(b"wav")
    sub = tmp_path / "goku"
    sub.mkdir()
    (sub / "goku_clip.mp3").write_bytes(b"mp3")
    (tmp_path / "ignorar.pth").write_bytes(b"pth")

    voces = xtts.buscar_voces_xtts(tmp_path)
    assert [v.nombre for v in voces] == ["homero_ref", "goku_clip"]


def test_servidor_configura_y_usa_xtts_con_cache_excluyendo_rvc(monkeypatch, tmp_path):
    client, estado = _crear_cliente(monkeypatch, tmp_path=tmp_path)
    estado.limitador.max_por_segundo = 20
    headers = {"X-VozChat-Token": estado.token}

    monkeypatch.setattr(
        servidor,
        "estado_xtts",
        lambda _dir: {
            "disponible": True,
            "ruta_instalacion": str(tmp_path / ".venv-xtts"),
            "voces": [{"nombre": "homero_ref"}],
        },
    )
    llamadas = []

    def fake_sintetizar_xtts(texto, nombre_voz, directorio=None, idioma="es"):
        llamadas.append((texto, nombre_voz, idioma))
        return AudioGenerado(np.ones(60, dtype=np.float32) * 0.25, 24000)

    monkeypatch.setattr(servidor, "sintetizar_xtts", fake_sintetizar_xtts)

    # Primero activa RVC, luego XTTS y verifica exclusión mutua
    r_rvc = client.post("/api/config", json={"modelo_rvc": "mi_voz"}, headers=headers)
    assert r_rvc.status_code == 200
    assert r_rvc.json()["config"]["modelo_rvc"] == "mi_voz"

    r_xtts = client.post("/api/config", json={"voz_xtts": "homero_ref"}, headers=headers)
    assert r_xtts.status_code == 200
    assert r_xtts.json()["config"]["voz_xtts"] == "homero_ref"
    assert r_xtts.json()["config"]["modelo_rvc"] is None

    est = client.get("/api/estado", headers=headers)
    assert est.status_code == 200
    assert est.json()["xtts"]["voces"] == [{"nombre": "homero_ref"}]

    h1 = client.post("/api/hablar", json={"texto": "Hola desde XTTS"}, headers=headers)
    h2 = client.post("/api/hablar", json={"texto": "Hola desde XTTS"}, headers=headers)
    assert h1.status_code == 200
    assert h1.json()["motor"] == "xtts"
    assert h1.json()["entrada"]["voz"] == "XTTS: homero_ref"
    assert h1.json()["desde_cache"] is False
    assert h2.json()["desde_cache"] is True
    assert len(llamadas) == 1
