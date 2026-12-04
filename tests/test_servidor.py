"""Pruebas de integración para el servidor FastAPI local y su seguridad."""

from fastapi.testclient import TestClient
import numpy as np

from vozchat import servidor
from vozchat.audio.dispositivos import DispositivoAudio
from vozchat.tts.edge import AudioGenerado


def _crear_cliente(monkeypatch, tmp_path=None):
    dispositivos = [
        DispositivoAudio(1, "Audífonos", 2, 48000.0, es_vb_cable=False),
        DispositivoAudio(2, "CABLE Input", 2, 44100.0, es_vb_cable=True),
    ]
    monkeypatch.setattr(servidor, "listar_dispositivos_salida", lambda *a, **kw: dispositivos)
    monkeypatch.setattr(servidor, "buscar_vb_cable", lambda *a, **kw: dispositivos[1])
    monkeypatch.setattr(servidor, "piper_disponible", lambda *a, **kw: False)

    async def fake_tts_ok():
        return True

    async def fake_voces():
        return [{"nombre": "es-MX-DaliaNeural", "genero": "Female", "idioma": "es-MX"}]

    async def fake_sintetizar_mp3(texto, voz="es-MX-DaliaNeural", velocidad=1.0):
        return b"mp3-simulado"

    monkeypatch.setattr(servidor, "verificar_edge_tts_async", fake_tts_ok)
    monkeypatch.setattr(servidor, "listar_voces_espanol_async", fake_voces)
    monkeypatch.setattr(servidor, "sintetizar_mp3_async", fake_sintetizar_mp3)
    monkeypatch.setattr(
        servidor,
        "decodificar_mp3",
        lambda b: AudioGenerado(np.ones(100, dtype=np.float32) * 0.25, 24000),
    )

    import vozchat.cola as cola_mod
    monkeypatch.setattr(cola_mod, "reproducir_pcm", lambda *a, **kw: None)
    monkeypatch.setattr(cola_mod, "detener_reproduccion", lambda: None)

    kwargs = {}
    if tmp_path is not None:
        kwargs["cache_dir"] = tmp_path / "cache"
        kwargs["frases_path"] = tmp_path / "frases.json"
        kwargs["voces_dir"] = tmp_path / "voces"
    estado = servidor.EstadoServidor(**kwargs)
    app = servidor.crear_app(estado)
    return TestClient(app), estado


def test_api_rechaza_sin_token_o_token_invalido(monkeypatch):
    client, _ = _crear_cliente(monkeypatch)

    assert client.get("/api/estado").status_code == 401
    assert client.post("/api/hablar", json={"texto": "Hola"}, headers={"X-VozChat-Token": "malo"}).status_code == 401


def test_inicio_inyecta_token_en_html(monkeypatch):
    client, estado = _crear_cliente(monkeypatch)
    resp = client.get("/")

    assert resp.status_code == 200
    assert estado.token in resp.text
    assert "__VOZCHAT_TOKEN__" not in resp.text


def test_flujo_completo_estado_hablar_config_y_detener(monkeypatch):
    client, estado = _crear_cliente(monkeypatch)
    headers = {"X-VozChat-Token": estado.token}

    estado_resp = client.get("/api/estado", headers=headers)
    assert estado_resp.status_code == 200
    assert estado_resp.json()["diagnostico"]["ok"] is True

    hablar_resp = client.post("/api/hablar", json={"texto": "Hola equipo"}, headers=headers)
    assert hablar_resp.status_code == 200
    datos = hablar_resp.json()
    assert datos["ok"] is True
    assert len(datos["historial"]) == 1
    assert datos["historial"][0]["texto"] == "Hola equipo"

    cfg_resp = client.post(
        "/api/config",
        json={"velocidad": 1.25, "volumen": 0.8, "monitor_id": 1},
        headers=headers,
    )
    assert cfg_resp.status_code == 200
    assert cfg_resp.json()["config"]["monitor_id"] == 1

    probar_resp = client.post("/api/probar", headers=headers)
    assert probar_resp.status_code == 200
    assert probar_resp.json()["nivel"] > 0

    detener_resp = client.post("/api/detener", headers=headers)
    assert detener_resp.status_code == 200


def test_historial_no_duplica_frases_repetidas(monkeypatch):
    client, estado = _crear_cliente(monkeypatch)
    estado.limitador.max_por_segundo = 10
    headers = {"X-VozChat-Token": estado.token}

    client.post("/api/hablar", json={"texto": "Hola"}, headers=headers)
    client.post("/api/hablar", json={"texto": "GG"}, headers=headers)
    resp = client.post("/api/hablar", json={"texto": "hola"}, headers=headers)

    assert resp.status_code == 200
    textos = [item["texto"] for item in resp.json()["historial"]]
    assert textos == ["hola", "GG"]
