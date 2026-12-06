"""Pruebas unitarias y de integración para voces personalizadas (RVC)."""

from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pytest

from tests.test_servidor import _crear_cliente
from vozchat import servidor
from vozchat.diagnostico import ejecutar_diagnostico
from vozchat.tts import rvc
from vozchat.tts.edge import AudioGenerado, ErrorTTS


def test_buscar_modelos_rvc_detecta_pth_y_index(tmp_path):
    (tmp_path / "voz_a.pth").write_bytes(b"pth")
    (tmp_path / "voz_a.index").write_bytes(b"idx")
    sub = tmp_path / "voz_b"
    sub.mkdir()
    (sub / "voz_b.pth").write_bytes(b"pth")

    modelos = rvc.buscar_modelos_rvc(tmp_path)
    assert [m.nombre for m in modelos] == ["voz_a", "voz_b"]
    assert modelos[0].ruta_index is not None
    assert modelos[1].ruta_index is None


def test_convertir_con_rvc_sin_backend_lanza_error(monkeypatch, tmp_path):
    (tmp_path / "mi_voz.pth").write_bytes(b"pth")
    monkeypatch.setattr(rvc, "_importar_opcional", lambda nombre: None)
    monkeypatch.setattr(rvc, "_worker_python", lambda: None)

    audio = AudioGenerado(muestras=np.ones(20, dtype=np.float32), frecuencia=24000)
    with pytest.raises(ErrorTTS, match="RVC no está instalado"):
        rvc.convertir_con_rvc(audio, "mi_voz", directorio=tmp_path)


def test_convertir_con_rvc_con_mock(monkeypatch, tmp_path):
    (tmp_path / "mi_voz.pth").write_bytes(b"pth")
    audio = AudioGenerado(muestras=np.ones(100, dtype=np.float32) * 0.2, frecuencia=24000)

    class FakeRVCInference:
        def __init__(self, device="cpu:0"):
            self.device = device

        def load_model(self, model_path, index_path=""):
            self.model_path = model_path

        def set_params(self, **kwargs):
            self.params = kwargs
            self.f0up_key = kwargs.get("f0up_key", 0)

        def infer_file(self, entrada, salida):
            rvc._guardar_wav_int16(
                Path(salida), np.ones(80, dtype=np.float32) * 0.5, 24000
            )

    monkeypatch.setattr(
        rvc,
        "_importar_opcional",
        lambda nombre: SimpleNamespace(RVCInference=FakeRVCInference)
        if nombre == "rvc_python.infer"
        else None,
    )

    convertido = rvc.convertir_con_rvc(audio, "mi_voz", pitch=4, directorio=tmp_path)
    assert convertido.frecuencia == 24000
    assert len(convertido.muestras) == 80


def test_diagnostico_muestra_fila_rvc_opcional():
    res = ejecutar_diagnostico(
        dispositivo_salida_id=None,
        dispositivo_monitor_id=None,
        edge_tts_ok=True,
        dispositivos=[],
        rvc_info={"backend_disponible": False, "gpu_disponible": False, "modelos": []},
    )
    fila_rvc = next(i for i in res["items"] if i["id"] == "rvc")
    assert fila_rvc["estado"] == "amarillo"
    assert "opcional" in fila_rvc["mensaje"]

    res_listo = ejecutar_diagnostico(
        dispositivo_salida_id=None,
        dispositivo_monitor_id=None,
        edge_tts_ok=True,
        dispositivos=[],
        rvc_info={"backend_disponible": True, "gpu_disponible": True, "modelos": []},
    )
    fila_listo = next(i for i in res_listo["items"] if i["id"] == "rvc")
    assert fila_listo["estado"] == "info"


def test_servidor_configura_y_usa_rvc_con_cache(monkeypatch, tmp_path):
    client, estado = _crear_cliente(monkeypatch, tmp_path=tmp_path)
    estado.limitador.max_por_segundo = 20
    headers = {"X-VozChat-Token": estado.token}

    monkeypatch.setattr(
        servidor,
        "estado_rvc",
        lambda: {
            "backend_disponible": True,
            "gpu_disponible": False,
            "modelos": [{"nombre": "mi_voz", "tiene_index": True}],
        },
    )
    llamadas_rvc = []

    def fake_convertir(
        audio,
        nombre_modelo,
        pitch=0,
        directorio=None,
        index_rate=0.75,
        protect=0.33,
        f0method="rmvpe",
    ):
        llamadas_rvc.append((nombre_modelo, pitch, index_rate, protect, f0method))
        return AudioGenerado(np.ones(50, dtype=np.float32) * 0.3, 24000)

    monkeypatch.setattr(servidor, "convertir_con_rvc", fake_convertir)

    cfg = client.post(
        "/api/config",
        json={"modelo_rvc": "mi_voz", "pitch_rvc": 3},
        headers=headers,
    )
    assert cfg.status_code == 200
    assert cfg.json()["config"]["modelo_rvc"] == "mi_voz"
    assert cfg.json()["config"]["pitch_rvc"] == 3

    r1 = client.post("/api/hablar", json={"texto": "Hola RVC"}, headers=headers)
    r2 = client.post("/api/hablar", json={"texto": "Hola RVC"}, headers=headers)
    assert r1.status_code == 200
    assert r1.json()["motor"] == "rvc"
    assert r1.json()["entrada"]["voz"] == "RVC: mi_voz"
    assert r1.json()["desde_cache"] is False
    assert r2.json()["desde_cache"] is True
    assert len(llamadas_rvc) == 1
    assert llamadas_rvc[0][2:] == (0.75, 0.33, "rmvpe")

    cfg_tune = client.post(
        "/api/config",
        json={"rvc_modo": "pm", "rvc_index_rate": 0.8, "rvc_protect": 0.4},
        headers=headers,
    )
    assert cfg_tune.status_code == 200
    assert cfg_tune.json()["config"]["rvc_modo"] == "pm"

    r3 = client.post("/api/hablar", json={"texto": "Hola RVC"}, headers=headers)
    assert r3.status_code == 200
    assert r3.json()["desde_cache"] is False
    assert len(llamadas_rvc) == 2
    assert llamadas_rvc[1][2:] == (0.8, 0.4, "pm")

    bad_cfg = client.post(
        "/api/config",
        json={"rvc_modo": "invalido"},
        headers=headers,
    )
    assert bad_cfg.status_code == 400


def test_importar_voz_valida_extension_y_guarda_en_voces(monkeypatch, tmp_path):
    client, estado = _crear_cliente(monkeypatch, tmp_path=tmp_path)
    headers = {"X-VozChat-Token": estado.token}

    malo = client.post(
        "/api/voces/importar",
        headers={**headers, "X-Archivo-Nombre": "../../evil.exe"},
        content=b"123",
    )
    assert malo.status_code == 400

    ok = client.post(
        "/api/voces/importar",
        headers={**headers, "X-Archivo-Nombre": "mi_voz.pth"},
        content=b"modelo-simulado",
    )
    assert ok.status_code == 200
    assert ok.json()["archivo"] == "mi_voz.pth"
    assert (tmp_path / "voces" / "mi_voz.pth").exists()


def test_descargar_instalador_rvc_bat(monkeypatch, tmp_path):
    client, estado = _crear_cliente(monkeypatch, tmp_path=tmp_path)
    headers = {"X-VozChat-Token": estado.token}

    resp = client.get("/api/rvc/descargar-instalador", headers=headers)
    assert resp.status_code == 200
    assert "instalar_rvc.bat" in resp.headers.get("content-disposition", "")
    assert ".venv-rvc" in resp.text


def test_guardar_y_desinstalar_rvc_y_abrir_vbcable(monkeypatch, tmp_path):
    client, estado = _crear_cliente(monkeypatch, tmp_path=tmp_path)
    rvc_dir = tmp_path / ".venv-rvc"
    rvc_dir.mkdir()
    (rvc_dir / "dummy.txt").write_text("x", encoding="utf-8")
    estado.rvc_dir = rvc_dir
    destino_bat = tmp_path / "elegido" / "instalar_rvc.bat"
    estado.elegir_ruta_rvc_callback = lambda: str(destino_bat)

    headers = {"X-VozChat-Token": estado.token}
    guardado = client.post("/api/rvc/guardar-instalador", headers=headers)
    assert guardado.status_code == 200
    assert guardado.json()["ok"] is True
    assert destino_bat.exists()

    desinst = client.post("/api/rvc/desinstalar", headers=headers)
    assert desinst.status_code == 200
    assert not rvc_dir.exists()

    abiertas = []
    monkeypatch.setattr(servidor.webbrowser, "open", lambda u: abiertas.append(u) or True)
    vb = client.post("/api/sistema/abrir-vbcable", headers=headers)
    assert vb.status_code == 200
    assert abiertas == ["https://vb-audio.com/Cable/"]

    prog = client.get("/api/rvc/progreso", headers=headers)
    assert prog.status_code == 200
    assert prog.json()["activo"] is False


def test_importar_carpeta_voz_copia_pth_e_index(monkeypatch, tmp_path):
    client, estado = _crear_cliente(monkeypatch, tmp_path=tmp_path)
    origen = tmp_path / "descarga_goku"
    origen.mkdir()
    (origen / "goku.pth").write_bytes(b"pth-valido")
    (origen / "added_goku.index").write_bytes(b"idx-valido")
    (origen / "readme.txt").write_text("ignorar", encoding="utf-8")

    estado.elegir_carpeta_voz_callback = lambda: str(origen)
    headers = {"X-VozChat-Token": estado.token}

    resp = client.post("/api/voces/importar-carpeta", headers=headers)
    assert resp.status_code == 200
    datos = resp.json()
    assert datos["carpeta"] == "descarga_goku"
    assert sorted(datos["archivos"]) == ["added_goku.index", "goku.pth"]
    assert (tmp_path / "voces" / "descarga_goku" / "goku.pth").exists()
    assert (tmp_path / "voces" / "descarga_goku" / "added_goku.index").exists()
    assert not (tmp_path / "voces" / "descarga_goku" / "readme.txt").exists()


def test_importar_archivos_nativos_copia_sin_truncar(monkeypatch, tmp_path):
    client, estado = _crear_cliente(monkeypatch, tmp_path=tmp_path)
    origen = tmp_path / "origen_nativo"
    origen.mkdir()
    pth = origen / "Xander.pth"
    idx = origen / "Xander.index"
    malo = origen / "malware.exe"
    pth.write_bytes(b"a" * 2048)
    idx.write_bytes(b"b" * 1024)
    malo.write_bytes(b"nope")

    estado.elegir_archivos_voz_callback = lambda: [str(pth), str(idx), str(malo)]
    headers = {"X-VozChat-Token": estado.token}

    resp = client.post("/api/voces/importar-archivos", headers=headers)
    assert resp.status_code == 200
    datos = resp.json()
    assert sorted(datos["archivos"]) == ["Xander.index", "Xander.pth"]
    assert (tmp_path / "voces" / "Xander.pth").read_bytes() == b"a" * 2048
    assert (tmp_path / "voces" / "Xander.index").exists()
    assert not (tmp_path / "voces" / "malware.exe").exists()


def test_parametros_recomendados_rvc_por_index(tmp_path):
    pth = tmp_path / "solo.pth"
    pth.write_bytes(b"pth")
    rec_sin_index = rvc.parametros_recomendados_rvc(
        rvc.ModeloRVC(nombre="solo", ruta_pth=pth, ruta_index=None)
    )
    assert rec_sin_index == {
        "rvc_index_rate": 0.0,
        "rvc_protect": 0.35,
        "rvc_modo": "rmvpe",
    }

    idx = tmp_path / "solo.index"
    idx.write_bytes(b"idx-chico")
    rec_chico = rvc.parametros_recomendados_rvc(
        rvc.ModeloRVC(nombre="solo", ruta_pth=pth, ruta_index=idx)
    )
    assert rec_chico == {
        "rvc_index_rate": 0.60,
        "rvc_protect": 0.35,
        "rvc_modo": "rmvpe",
    }


def test_servidor_autodetecta_rvc_y_alterna_modo_manual(monkeypatch, tmp_path):
    client, estado = _crear_cliente(monkeypatch, tmp_path=tmp_path)
    headers = {"X-VozChat-Token": estado.token}

    voces = tmp_path / "voces"
    voces.mkdir(parents=True, exist_ok=True)
    (voces / "solo_pth.pth").write_bytes(b"pth1")
    (voces / "con_idx.pth").write_bytes(b"pth2")
    (voces / "con_idx.index").write_bytes(b"idx2")

    r_solo = client.post(
        "/api/config",
        json={"modelo_rvc": "solo_pth"},
        headers=headers,
    )
    assert r_solo.status_code == 200
    assert r_solo.json()["config"]["rvc_manual"] is False
    assert r_solo.json()["config"]["rvc_index_rate"] == 0.0
    assert r_solo.json()["config"]["rvc_protect"] == 0.35

    r_idx = client.post(
        "/api/config",
        json={"modelo_rvc": "con_idx"},
        headers=headers,
    )
    assert r_idx.status_code == 200
    assert r_idx.json()["config"]["rvc_index_rate"] == 0.60
    assert r_idx.json()["config"]["rvc_protect"] == 0.35

    r_manual = client.post(
        "/api/config",
        json={"rvc_manual": True, "rvc_index_rate": 0.9, "rvc_modo": "pm"},
        headers=headers,
    )
    assert r_manual.status_code == 200
    assert r_manual.json()["config"]["rvc_manual"] is True
    assert r_manual.json()["config"]["rvc_index_rate"] == 0.9
    assert r_manual.json()["config"]["rvc_modo"] == "pm"

    r_keep = client.post(
        "/api/config",
        json={"modelo_rvc": "solo_pth"},
        headers=headers,
    )
    assert r_keep.status_code == 200
    assert r_keep.json()["config"]["rvc_index_rate"] == 0.9
    assert r_keep.json()["config"]["rvc_modo"] == "pm"

    r_auto = client.post(
        "/api/config",
        json={"rvc_manual": False},
        headers=headers,
    )
    assert r_auto.status_code == 200
    assert r_auto.json()["config"]["rvc_manual"] is False
    assert r_auto.json()["config"]["rvc_index_rate"] == 0.0
    assert r_auto.json()["config"]["rvc_protect"] == 0.35
    assert r_auto.json()["config"]["rvc_modo"] == "rmvpe"


def test_buscar_modelos_empareja_index_con_sufijos_de_entrenamiento(tmp_path):
    (tmp_path / "MuebleOAlgo_e250_s8500.pth").write_bytes(b"pth")
    idx = tmp_path / "added_IVF959_Flat_nprobe_1_MuebleOAlgo_v2.index"
    idx.write_bytes(b"idx")

    modelos = rvc.buscar_modelos_rvc(tmp_path)
    assert len(modelos) == 1
    assert modelos[0].nombre == "MuebleOAlgo_e250_s8500"
    assert modelos[0].ruta_index == idx


def test_estado_servidor_crea_carpeta_voces_al_iniciar(tmp_path):
    voces_nuevas = tmp_path / "voces_primera_vez"
    assert not voces_nuevas.exists()
    servidor.EstadoServidor(
        cache_dir=tmp_path / "cache",
        frases_path=tmp_path / "cache" / "frases.json",
        voces_dir=voces_nuevas,
    )
    assert voces_nuevas.is_dir()
