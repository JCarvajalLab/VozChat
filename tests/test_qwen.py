"""Pruebas unitarias y de integración para síntesis Zero-Shot Qwen3-TTS."""

import threading
import time
from types import SimpleNamespace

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

    def fake_sintetizar_qwen(
        texto, nombre_voz, directorio=None, idioma="Spanish", motor="faster"
    ):
        llamadas.append((texto, nombre_voz, idioma, motor))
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
    precalentados = []
    monkeypatch.setattr(servidor, "detener_worker_qwen", lambda: detenidos.append("qwen"))
    monkeypatch.setattr(
        servidor,
        "precalentar_worker_qwen",
        lambda d=None, motor="faster": precalentados.append((d, motor)),
    )

    r_qwen_modo = client.post("/api/motor/modo", json={"modo": "qwen"}, headers=headers)
    assert r_qwen_modo.status_code == 200
    assert r_qwen_modo.json()["modo"] == "qwen"
    assert detenidos == []
    assert len(precalentados) == 1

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


def test_detectar_gpu_vram_clasifica_modos(monkeypatch):
    def fake_run(salida: str, rc: int = 0):
        return lambda *a, **kw: SimpleNamespace(returncode=rc, stdout=salida, stderr="")

    monkeypatch.setattr(qwen.subprocess, "run", fake_run("NVIDIA GeForce RTX 3060, 12288\n"))
    g12 = qwen.detectar_gpu_vram(forzar=True)
    assert g12["disponible"] is True
    assert g12["vram_gb"] == 12.0
    assert g12["recomendacion"] == "faster"

    monkeypatch.setattr(qwen.subprocess, "run", fake_run("NVIDIA GeForce RTX 3050, 4096\n"))
    g4 = qwen.detectar_gpu_vram(forzar=True)
    assert g4["recomendacion"] == "standard"

    monkeypatch.setattr(qwen.subprocess, "run", fake_run("", rc=1))
    g0 = qwen.detectar_gpu_vram(forzar=True)
    assert g0["disponible"] is False
    assert g0["recomendacion"] == "tts"


def test_detectar_gpu_vram_reporta_gpu_amd_no_compatible(monkeypatch):
    def fake_run(cmd, **_kw):
        if cmd[0] == "nvidia-smi":
            return SimpleNamespace(returncode=1, stdout="", stderr="")
        return SimpleNamespace(returncode=0, stdout="AMD Radeon RX 7800 XT\n", stderr="")

    monkeypatch.setattr(qwen.sys, "platform", "win32")
    monkeypatch.setattr(qwen.subprocess, "run", fake_run)
    g_amd = qwen.detectar_gpu_vram(forzar=True)
    assert g_amd["disponible"] is False
    assert g_amd["nombre"] == "AMD Radeon RX 7800 XT"
    assert g_amd["vram_gb"] == 0.0
    assert g_amd["recomendacion"] == "tts"
    assert "NVIDIA CUDA" in str(g_amd["mensaje"])


def test_servidor_qwen_encola_audio_completo_continuo_y_guarda_cache(monkeypatch, tmp_path):
    client, estado = _crear_cliente(monkeypatch, tmp_path=tmp_path)
    estado.limitador.max_por_segundo = 20
    headers = {"X-VozChat-Token": estado.token}
    voces_dir = tmp_path / "voces"
    voces_dir.mkdir(exist_ok=True)
    (voces_dir / "homero_ref.wav").write_bytes(b"wav")
    estado.voces_dir = voces_dir

    llamadas = []

    def fake_sintetizar(texto, nombre_voz, directorio=None, idioma="Spanish", motor="faster"):
        llamadas.append((texto, nombre_voz, idioma, motor))
        return AudioGenerado(np.ones(100, dtype=np.float32) * 0.3, 24000)

    monkeypatch.setattr(servidor, "sintetizar_qwen", fake_sintetizar)
    encolados = []
    monkeypatch.setattr(estado.cola, "encolar", lambda elem: (encolados.append(len(elem.audio.muestras)), len(encolados))[1])

    client.post("/api/config", json={"voz_qwen": "homero_ref"}, headers=headers)
    h1 = client.post("/api/hablar", json={"texto": "Hola en bloque único"}, headers=headers)
    assert h1.status_code == 200
    assert h1.json()["motor"] == "qwen"
    assert h1.json()["desde_cache"] is False
    assert encolados == [100]

    encolados.clear()
    h2 = client.post("/api/hablar", json={"texto": "Hola en bloque único"}, headers=headers)
    assert h2.status_code == 200
    assert h2.json()["desde_cache"] is True
    assert encolados == [100]
    assert len(llamadas) == 1


def test_validar_motor_qwen_por_vram():
    ok_fast, _ = qwen.validar_motor_qwen("faster", {"disponible": True, "vram_gb": 8.0})
    ok_std, _ = qwen.validar_motor_qwen("standard", {"disponible": True, "vram_gb": 4.0})
    fail_fast, msg_fast = qwen.validar_motor_qwen("faster", {"disponible": True, "vram_gb": 4.0})
    fail_std, msg_std = qwen.validar_motor_qwen("standard", {"disponible": False, "vram_gb": 0.0})

    assert ok_fast is True
    assert ok_std is True
    assert fail_fast is False and "6 GB" in msg_fast
    assert fail_std is False and "4 GB" in msg_std


def test_servidor_rechaza_y_cambia_qwen_motor_segun_vram(monkeypatch, tmp_path):
    client, estado = _crear_cliente(monkeypatch, tmp_path=tmp_path)
    headers = {"X-VozChat-Token": estado.token}
    detenidos = []
    monkeypatch.setattr(servidor, "detener_worker_qwen", lambda: detenidos.append("stop"))

    monkeypatch.setattr(qwen, "detectar_gpu_vram", lambda forzar=False: {"disponible": True, "vram_gb": 4.0})
    r_fail = client.post("/api/config", json={"qwen_motor": "faster"}, headers=headers)
    assert r_fail.status_code == 400
    assert "6 GB" in r_fail.json()["detail"]

    r_std = client.post("/api/config", json={"qwen_motor": "standard"}, headers=headers)
    assert r_std.status_code == 200
    assert r_std.json()["config"]["qwen_motor"] == "standard"
    assert detenidos == ["stop"]

    monkeypatch.setattr(qwen, "detectar_gpu_vram", lambda forzar=False: {"disponible": True, "vram_gb": 8.0})
    r_fast = client.post("/api/config", json={"qwen_motor": "faster"}, headers=headers)
    assert r_fast.status_code == 200
    assert r_fast.json()["config"]["qwen_motor"] == "faster"
    assert detenidos == ["stop", "stop"]


def test_detener_worker_qwen_no_bloquea_con_lock_ocupado(monkeypatch):
    eventos = []

    class FakeProc:
        stdin = None

        def kill(self):
            eventos.append("kill")

        def wait(self, timeout=None):
            eventos.append(f"wait:{timeout}")
            return 0

    lock_tomado = threading.Event()
    liberar_lock = threading.Event()

    def ocupar_worker_lock():
        with qwen._WORKER_LOCK:
            lock_tomado.set()
            liberar_lock.wait(timeout=3)

    hilo = threading.Thread(target=ocupar_worker_lock, daemon=True)
    hilo.start()
    assert lock_tomado.wait(timeout=1)

    epoch_inicial = qwen._WORKER_EPOCH
    monkeypatch.setattr(qwen, "_WORKER_PROC", FakeProc())
    monkeypatch.setattr(qwen, "_WORKER_MOTOR", "faster")

    try:
        t0 = time.perf_counter()
        qwen.detener_worker_qwen()
        elapsed = time.perf_counter() - t0
    finally:
        liberar_lock.set()
        hilo.join(timeout=2)

    assert elapsed < 1.0
    assert eventos == ["kill", "wait:2"]
    assert qwen._WORKER_PROC is None
    assert qwen._WORKER_MOTOR is None
    assert qwen._WORKER_EPOCH == epoch_inicial + 1


def test_detener_vacio_y_cancelacion_sintesis_descarta_audio(monkeypatch, tmp_path):
    client, estado = _crear_cliente(monkeypatch, tmp_path=tmp_path)
    headers = {"X-VozChat-Token": estado.token}
    voces_dir = tmp_path / "voces"
    voces_dir.mkdir(exist_ok=True)
    (voces_dir / "homero_ref.wav").write_bytes(b"wav")
    estado.voces_dir = voces_dir

    r_vacio = client.post("/api/detener", headers=headers)
    assert r_vacio.status_code == 200
    assert r_vacio.json() == {"ok": True, "detenido": False, "cancelo_sintesis": False}

    r_cola = client.get("/api/cola", headers=headers)
    assert r_cola.status_code == 200
    assert r_cola.json() == {"pendientes": 0, "reproduciendo": False, "sintetizando": False}

    detenidos = []
    encolados = []
    monkeypatch.setattr(servidor, "detener_worker_qwen", lambda: detenidos.append("stop"))
    monkeypatch.setattr(estado.cola, "encolar", lambda elem: encolados.append(elem) or 1)

    iniciado = threading.Event()
    continuar = threading.Event()

    def fake_lento(texto, nombre_voz, directorio=None, idioma="Spanish", motor="faster"):
        iniciado.set()
        continuar.wait(timeout=3)
        return AudioGenerado(np.ones(80, dtype=np.float32) * 0.2, 24000)

    monkeypatch.setattr(servidor, "sintetizar_qwen", fake_lento)
    client.post("/api/config", json={"voz_qwen": "homero_ref"}, headers=headers)

    resultado_hablar = {}

    def llamar_hablar():
        resp = client.post("/api/hablar", json={"texto": "Frase cancelada"}, headers=headers)
        resultado_hablar["status"] = resp.status_code
        resultado_hablar["json"] = resp.json()

    hilo = threading.Thread(target=llamar_hablar, daemon=True)
    hilo.start()
    assert iniciado.wait(timeout=2)

    r_cancel = client.post("/api/detener", headers=headers)
    continuar.set()
    hilo.join(timeout=3)

    assert r_cancel.status_code == 200
    assert r_cancel.json()["detenido"] is True
    assert r_cancel.json()["cancelo_sintesis"] is True
    assert detenidos == ["stop"]
    assert resultado_hablar["status"] == 200
    assert resultado_hablar["json"]["cancelado"] is True
    assert encolados == []


def test_servidor_rechaza_y_no_cachea_silencio_qwen(monkeypatch, tmp_path):
    client, estado = _crear_cliente(monkeypatch, tmp_path=tmp_path)
    headers = {"X-VozChat-Token": estado.token}
    voces_dir = tmp_path / "voces"
    voces_dir.mkdir(exist_ok=True)
    (voces_dir / "homero_ref.wav").write_bytes(b"wav")
    estado.voces_dir = voces_dir

    llamadas = []

    def fake_silencio(texto, nombre_voz, directorio=None, idioma="Spanish", motor="faster"):
        llamadas.append(texto)
        return AudioGenerado(np.zeros(2400, dtype=np.float32), 24000)

    monkeypatch.setattr(servidor, "sintetizar_qwen", fake_silencio)
    client.post("/api/config", json={"voz_qwen": "homero_ref"}, headers=headers)

    r1 = client.post("/api/hablar", json={"texto": "¡D'oh!"}, headers=headers)
    r2 = client.post("/api/hablar", json={"texto": "¡D'oh!"}, headers=headers)
    assert r1.status_code == 422
    assert "silencio" in r1.json()["detail"].lower()
    assert r2.status_code == 422
    assert len(llamadas) == 2







