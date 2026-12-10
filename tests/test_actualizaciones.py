"""Pruebas unitarias e integración para comprobación de actualizaciones y Qwen3."""

from pathlib import Path

from fastapi.testclient import TestClient

from vozchat import __version__, actualizaciones
from vozchat.config import Configuracion
from vozchat.servidor import EstadoServidor, crear_app


def test_es_version_mayor_compara_semver_con_prefijo():
    assert actualizaciones.es_version_mayor("v1.3.1", "1.3.0") is True
    assert actualizaciones.es_version_mayor("v1.3.0", "1.3.0") is False
    assert actualizaciones.es_version_mayor("v1.2.9", "1.3.0") is False
    assert actualizaciones.es_version_mayor("2.0.0", "1.9.9") is True


def test_consultar_actualizacion_github_detecta_nueva_version(monkeypatch):
    class RespFake:
        status_code = 200

        def json(self):
            return {
                "tag_name": "v9.9.0",
                "html_url": "https://github.com/JCarvajalLab/VozChat/releases/tag/v9.9.0",
                "body": "Mejoras de prueba",
            }

    monkeypatch.setattr(actualizaciones.httpx, "get", lambda *a, **k: RespFake())
    res = actualizaciones.consultar_actualizacion_github("1.3.0")
    assert res["hay_actualizacion"] is True
    assert res["version_remota"] == "v9.9.0"
    assert res["url"] == "https://github.com/JCarvajalLab/VozChat/releases/tag/v9.9.0"


def test_consultar_actualizacion_github_rechaza_url_externa(monkeypatch):
    class RespFake:
        status_code = 200

        def json(self):
            return {
                "tag_name": "v9.9.0",
                "html_url": "https://sitio-malicioso.example.com/exe",
                "body": "",
            }

    monkeypatch.setattr(actualizaciones.httpx, "get", lambda *a, **k: RespFake())
    res = actualizaciones.consultar_actualizacion_github("1.3.0")
    assert res["hay_actualizacion"] is True
    assert res["url"] == actualizaciones.GITHUB_RELEASES_WEB


def test_estado_version_qwen_detecta_paquete_y_version_minima(tmp_path: Path, monkeypatch):
    site = tmp_path / "Lib" / "site-packages" / "faster_qwen3_tts-0.0.5.dist-info"
    site.mkdir(parents=True)
    (site / "METADATA").write_text("Name: faster-qwen3-tts\nVersion: 0.0.5\n", encoding="utf-8")

    monkeypatch.setitem(actualizaciones.QWEN_VERSIONES_MINIMAS, "faster-qwen3-tts", "0.2.0")
    info = actualizaciones.estado_version_qwen(tmp_path)
    assert info["instalado"] is True
    assert info["paquete"] == "faster-qwen3-tts"
    assert info["version_instalada"] == "0.0.5"
    assert info["requiere_actualizacion"] is True


def test_endpoint_actualizacion_y_abrir_descarga(tmp_path: Path, monkeypatch):
    monkeypatch.setenv("VOZCHAT_CACHE", "0")
    estado = EstadoServidor(
        config=Configuracion(),
        token="tok-upd",
        salida_id=1,
        cache_dir=tmp_path / "cache",
        voces_dir=tmp_path / "voces",
        qwen_dir=tmp_path / ".venv-qwen",
    )
    app = crear_app(estado=estado)
    client = TestClient(app)

    monkeypatch.setattr(
        "vozchat.servidor.consultar_actualizacion_github",
        lambda v: {
            "hay_actualizacion": True,
            "version_actual": v,
            "version_remota": "v2.0.0",
            "url": "https://github.com/JCarvajalLab/VozChat/releases/tag/v2.0.0",
            "notas": "Release",
        },
    )

    resp = client.get("/api/sistema/actualizacion", headers={"X-VozChat-Token": "tok-upd"})
    assert resp.status_code == 200
    data = resp.json()
    assert data["hay_actualizacion"] is True
    assert data["version_actual"] == __version__
    assert data["qwen_actualizacion"]["instalado"] is False

    abiertos = []
    monkeypatch.setattr("vozchat.servidor.webbrowser.open", lambda url: abiertos.append(url))
    resp_open = client.post(
        "/api/sistema/abrir-descarga",
        json={"url": "https://sitio-falso.com"},
        headers={"X-VozChat-Token": "tok-upd"},
    )
    assert resp_open.status_code == 200
    assert abiertos == [actualizaciones.GITHUB_RELEASES_WEB]


def test_qwen_disponible_ignora_entorno_parcial_y_cancelar_limpia(tmp_path: Path, monkeypatch):
    from vozchat.tts import qwen

    qwen_dir = tmp_path / ".venv-qwen"
    (qwen_dir / "Scripts").mkdir(parents=True)
    (qwen_dir / "Scripts" / "python.exe").write_text("", encoding="utf-8")
    monkeypatch.setattr(qwen, "carpeta_qwen", lambda: qwen_dir)

    # Solo python.exe sin paquetes instalados -> NO disponible
    assert qwen.qwen_disponible() is False

    # Con paquete instalado pero con marcador .instalando -> NO disponible
    pkg = qwen_dir / "Lib" / "site-packages" / "faster_qwen3_tts"
    pkg.mkdir(parents=True)
    marcador = qwen_dir / ".instalando"
    marcador.write_text("1", encoding="utf-8")
    assert qwen.qwen_disponible() is False

    # Sin marcador y con paquete -> disponible
    marcador.unlink()
    assert qwen.qwen_disponible() is True

    # Cancelar instalación elimina .venv-qwen y reinicia progreso
    monkeypatch.setenv("VOZCHAT_CACHE", "0")
    estado = EstadoServidor(
        config=Configuracion(),
        token="tok-cancel",
        salida_id=1,
        cache_dir=tmp_path / "cache",
        voces_dir=tmp_path / "voces",
        qwen_dir=qwen_dir,
    )
    app = crear_app(estado=estado)
    client = TestClient(app)
    resp = client.post("/api/qwen/cancelar-instalacion", headers={"X-VozChat-Token": "tok-cancel"})
    assert resp.status_code == 200
    assert resp.json()["progreso"]["activo"] is False
    assert not qwen_dir.exists()
