"""Pruebas unitarias y de integración para síntesis Zero-Shot Qwen3-TTS."""

import numpy as np

from tests.test_servidor import _crear_cliente
from vozchat import servidor
from vozchat.audio.dispositivos import DispositivoAudio
from vozchat.diagnostico import ejecutar_diagnostico
from vozchat.tts import qwen
from vozchat.tts._qwen_worker import (
    calcular_max_new_tokens,
    dividir_oraciones,
    es_frase_ultracorta,
    normalizar_segmento_qwen,
)
from vozchat.tts.edge import AudioGenerado


def test_buscar_voces_qwen_detecta_wav_y_mp3(tmp_path):
    (tmp_path / "homero_ref.wav").write_bytes(b"wav")
    (tmp_path / "ignorar.pth").write_bytes(b"pth")

    voces = qwen.buscar_voces_qwen(tmp_path)
    assert [v.nombre for v in voces] == ["homero_ref"]


def test_servidor_configura_y_usa_qwen_con_cache_y_modo(monkeypatch, tmp_path):
    client, estado = _crear_cliente(monkeypatch, tmp_path=tmp_path)
    estado.limitador.max_por_segundo = 20
    headers = {"X-VozChat-Token": estado.token}

    monkeypatch.setattr(
        servidor,
        "estado_qwen",
        lambda _dir: {
            "disponible": True,
            "ruta_instalacion": str(tmp_path / ".venv-qwen"),
            "voces": [{"nombre": "homero_ref"}],
        },
    )
    llamadas = []

    def fake_sintetizar_qwen(texto, nombre_voz, directorio=None, idioma="Spanish"):
        llamadas.append((texto, nombre_voz, idioma))
        return AudioGenerado(np.ones(60, dtype=np.float32) * 0.25, 24000)

    monkeypatch.setattr(servidor, "sintetizar_qwen", fake_sintetizar_qwen)

    r_qwen = client.post("/api/config", json={"voz_qwen": "homero_ref"}, headers=headers)
    assert r_qwen.status_code == 200
    assert r_qwen.json()["config"]["voz_qwen"] == "homero_ref"
    assert r_qwen.json()["config"]["modo_motor"] == "qwen"

    est = client.get("/api/estado", headers=headers)
    assert est.status_code == 200
    assert est.json()["qwen"]["voces"] == [{"nombre": "homero_ref"}]

    h1 = client.post("/api/hablar", json={"texto": "Hola desde Qwen3"}, headers=headers)
    h2 = client.post("/api/hablar", json={"texto": "Hola desde Qwen3"}, headers=headers)
    assert h1.status_code == 200
    assert h1.json()["motor"] == "qwen"
    assert h1.json()["entrada"]["voz"] == "Qwen3: homero_ref"
    assert h1.json()["desde_cache"] is False
    assert h2.json()["desde_cache"] is True
    assert len(llamadas) == 1

    detenidos = []
    monkeypatch.setattr(servidor, "detener_worker_qwen", lambda: detenidos.append("qwen"))

    r_qwen_modo = client.post("/api/motor/modo", json={"modo": "qwen"}, headers=headers)
    assert r_qwen_modo.status_code == 200
    assert r_qwen_modo.json()["modo"] == "qwen"
    assert detenidos == []

    # En modo qwen sin clip seleccionado debe rechazar con 400
    estado.voz_qwen = None
    h_sin_clip = client.post("/api/hablar", json={"texto": "Sin voz"}, headers=headers)
    assert h_sin_clip.status_code == 400
    assert h_sin_clip.json()["detail"] == "Seleccione la voz clonada."

    estado.voz_qwen = "homero_ref"
    r_modo = client.post("/api/motor/modo", json={"modo": "tts"}, headers=headers)
    assert r_modo.status_code == 200
    assert r_modo.json()["modo"] == "tts"
    assert r_modo.json()["voz_qwen"] is None
    assert detenidos == ["qwen"]


def test_dividir_oraciones_cortas_y_largas():
    assert dividir_oraciones("Hola mundo. ¿Cómo estás?") == ["Hola mundo. ¿Cómo estás?"]

    largo = (
        "Esta es la primera oración larga que supera un poco el límite corto. "
        "Luego viene una segunda oración bastante extensa con comas, pausas intermedias, y palabras adicionales para forzar un corte limpio en segmentos."
    )
    segmentos = dividir_oraciones(largo, max_chars=90)
    assert len(segmentos) >= 3
    assert all(len(s) <= 90 for s in segmentos)


def test_guardar_texto_referencia_qwen_y_endpoint_icl(monkeypatch, tmp_path):
    voces_dir = tmp_path / "voces"
    voces_dir.mkdir()
    clip = voces_dir / "homero_ref.wav"
    clip.write_bytes(b"wav")

    client, estado = _crear_cliente(monkeypatch, tmp_path=tmp_path)
    estado.voces_dir = voces_dir
    headers = {"X-VozChat-Token": estado.token}

    res = client.post(
        "/api/qwen/ref-text",
        json={"nombre_voz": "homero_ref", "ref_text": "Ocho y cincuenta y ocho."},
        headers=headers,
    )
    assert res.status_code == 200
    assert clip.with_suffix(".txt").read_text(encoding="utf-8") == "Ocho y cincuenta y ocho."

    estado_json = qwen.estado_qwen(voces_dir)
    assert estado_json["voces"] == [
        {"nombre": "homero_ref", "ref_text": "Ocho y cincuenta y ocho.", "tiene_txt": True}
    ]

    res_clear = client.post(
        "/api/qwen/ref-text",
        json={"nombre_voz": "homero_ref", "ref_text": "   "},
        headers=headers,
    )
    assert res_clear.status_code == 200
    assert not clip.with_suffix(".txt").exists()

    res_404 = client.post(
        "/api/qwen/ref-text",
        json={"nombre_voz": "no_existe", "ref_text": "Hola"},
        headers=headers,
    )
    assert res_404.status_code == 404


def test_diagnostico_muestra_fila_qwen_y_endpoints_instalacion(monkeypatch, tmp_path):
    cable = DispositivoAudio(0, "CABLE Input (VB-Audio)", 2, 48000, es_vb_cable=True, es_virtual=True)

    diag_no = ejecutar_diagnostico(
        dispositivo_salida_id=0,
        dispositivo_monitor_id=None,
        edge_tts_ok=True,
        dispositivos=[cable],
        qwen_info={"disponible": False, "ruta_instalacion": str(tmp_path / ".venv-qwen"), "voces": []},
    )
    fila_no = next(i for i in diag_no["items"] if i["id"] == "qwen")
    assert fila_no["estado"] == "amarillo"
    assert fila_no["accion"] == "descargar_qwen_bat"

    diag_info = ejecutar_diagnostico(
        dispositivo_salida_id=0,
        dispositivo_monitor_id=None,
        edge_tts_ok=True,
        dispositivos=[cable],
        qwen_info={"disponible": True, "ruta_instalacion": str(tmp_path / ".venv-qwen"), "voces": []},
    )
    fila_info = next(i for i in diag_info["items"] if i["id"] == "qwen")
    assert fila_info["estado"] == "info"
    assert fila_info["accion"] == "desinstalar_qwen"

    diag_ok = ejecutar_diagnostico(
        dispositivo_salida_id=0,
        dispositivo_monitor_id=None,
        edge_tts_ok=True,
        dispositivos=[cable],
        qwen_info={
            "disponible": True,
            "ruta_instalacion": str(tmp_path / ".venv-qwen"),
            "voces": [{"nombre": "Naruto"}],
        },
    )
    fila_ok = next(i for i in diag_ok["items"] if i["id"] == "qwen")
    assert fila_ok["estado"] == "verde"

    client, estado = _crear_cliente(monkeypatch, tmp_path=tmp_path)
    headers = {"X-VozChat-Token": estado.token}
    qwen_dir = tmp_path / ".venv-qwen"
    qwen_dir.mkdir()
    (qwen_dir / "dummy.txt").write_text("x", encoding="utf-8")
    estado.qwen_dir = qwen_dir
    destino_bat = tmp_path / "elegido" / "instalar_qwen.bat"
    estado.elegir_ruta_qwen_callback = lambda: str(destino_bat)

    guardado = client.post("/api/qwen/guardar-instalador", headers=headers)
    assert guardado.status_code == 200
    assert guardado.json()["ok"] is True
    assert destino_bat.exists()

    prog = client.get("/api/qwen/progreso", headers=headers)
    assert prog.status_code == 200
    assert prog.json()["activo"] is False

    desinst = client.post("/api/qwen/desinstalar", headers=headers)
    assert desinst.status_code == 200
    assert not qwen_dir.exists()


def test_helpers_anti_alucinacion_qwen():
    assert normalizar_segmento_qwen("espera") == "espera."
    assert normalizar_segmento_qwen("¡No puedo hablar!") == "¡No puedo hablar!"
    assert normalizar_segmento_qwen("jaja...") == "jaja..."

    assert es_frase_ultracorta("espera") is True
    assert es_frase_ultracorta("jaja") is True
    assert es_frase_ultracorta("ya voy") is True
    assert es_frase_ultracorta("No puedo hablar") is False

    assert calcular_max_new_tokens("espera.") == 47
    assert calcular_max_new_tokens("x") == 36
    assert calcular_max_new_tokens("a" * 400) == 512



