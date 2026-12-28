"""Pruebas del módulo de dictado por voz (faster-whisper), diagnóstico y API."""

from __future__ import annotations

from pathlib import Path
from unittest.mock import patch

import numpy as np
from fastapi.testclient import TestClient

from vozchat.audio.dictado import (
    GestorDictado,
    aplicar_enfasis_por_volumen,
    dictado_disponible,
    estado_instalacion_dictado,
)
from vozchat.diagnostico import ejecutar_diagnostico
from vozchat.rutas import carpeta_whisper, ruta_worker_whisper
from vozchat.servidor import EstadoServidor, crear_app


def _crear_venv_whisper_simulado(base: Path) -> Path:
    venv = base / ".venv-whisper"
    py = venv / "Scripts" / "python.exe"
    py.parent.mkdir(parents=True, exist_ok=True)
    py.write_bytes(b"fake")
    pkg = venv / "Lib" / "site-packages" / "faster_whisper"
    pkg.mkdir(parents=True, exist_ok=True)
    (pkg / "__init__.py").write_text("", encoding="utf-8")
    return venv


def test_rutas_whisper() -> None:
    assert carpeta_whisper().name == ".venv-whisper"
    assert ruta_worker_whisper().name == "_whisper_worker.py"
    assert ruta_worker_whisper().is_file()


def test_dictado_disponible_y_estado(tmp_path: Path) -> None:
    inexistente = tmp_path / ".venv-whisper"
    assert not dictado_disponible(inexistente)
    info = estado_instalacion_dictado(inexistente)
    assert info["disponible"] is False
    assert info["modelo"] == "small"

    creado = _crear_venv_whisper_simulado(tmp_path)
    assert dictado_disponible(creado)
    assert estado_instalacion_dictado(creado)["disponible"] is True

    # Marcador de instalación en curso invalida temporalmente
    (creado / ".instalando").write_text("1", encoding="utf-8")
    assert not dictado_disponible(creado)


def test_enfasis_por_volumen() -> None:
    assert aplicar_enfasis_por_volumen("hola mundo.", 0.05, 0.2) == "hola mundo."
    assert aplicar_enfasis_por_volumen("hola mundo.", 0.25, 0.9) == "¡hola mundo!"
    assert aplicar_enfasis_por_volumen("¿cómo estás?", 0.25, 0.9) == "¿cómo estás?"
    assert aplicar_enfasis_por_volumen("¡ya voy!", 0.25, 0.9) == "¡ya voy!"


def test_diagnostico_incluye_dictado_es_y_en() -> None:
    res_off_es = ejecutar_diagnostico(
        dispositivo_salida_id=None,
        dispositivo_monitor_id=None,
        edge_tts_ok=True,
        dispositivos=[],
        dictado_info={"disponible": False, "ruta_instalacion": "C:/VozChat/.venv-whisper", "modelo": "small"},
        idioma="es",
    )
    item_es = next(i for i in res_off_es["items"] if i["id"] == "dictado")
    assert item_es["estado"] == "amarillo"
    assert item_es["accion"] == "instalar_dictado"

    res_on_en = ejecutar_diagnostico(
        dispositivo_salida_id=None,
        dispositivo_monitor_id=None,
        edge_tts_ok=True,
        dispositivos=[],
        dictado_info={"disponible": True, "ruta_instalacion": "C:/VozChat/.venv-whisper", "modelo": "small"},
        idioma="en",
    )
    item_en = next(i for i in res_on_en["items"] if i["id"] == "dictado")
    assert item_en["estado"] == "verde"
    assert item_en["accion"] == "desinstalar_dictado"
    assert "Ready" in item_en["mensaje"]


def test_gestor_dictado_usa_tap_y_restaura_silencio(tmp_path: Path) -> None:
    venv = _crear_venv_whisper_simulado(tmp_path)
    gestor = GestorDictado()

    class MezcladorFake:
        def __init__(self) -> None:
            self.silenciado = False
            self.tap = None

        def esta_activo(self) -> bool:
            return True

        def esta_silenciado(self) -> bool:
            return self.silenciado

        def establecer_silencio(self, val: bool) -> bool:
            self.silenciado = val
            return val

        def establecer_tap_dictado(self, cb) -> None:
            self.tap = cb

    mezclador = MezcladorFake()
    with patch("vozchat.audio.dictado._transcribir_wav_worker", return_value="hola prueba."):
        st_ini = gestor.iniciar(whisper_dir=venv, idioma="es", mezclador=mezclador)
        assert st_ini["escuchando"] is True
        assert mezclador.silenciado is True
        assert mezclador.tap is not None

        # Simular 0.5 s de habla + 1.0 s de silencio
        habla = np.full(8000, 0.08, dtype=np.float32)
        silencio = np.zeros(16000, dtype=np.float32)
        mezclador.tap(habla, 16000)
        mezclador.tap(silencio, 16000)

        st_fin = gestor.detener(mezclador=mezclador)
        assert st_fin["escuchando"] is False
        assert mezclador.silenciado is False
        assert mezclador.tap is None

        # Esperar brevemente a que el hilo procese el segmento
        import time

        textos: list[str] = []
        for _ in range(30):
            st = gestor.consumir_estado(venv)
            if st["textos"]:
                textos.extend(st["textos"])
                break
            time.sleep(0.05)
        assert "hola prueba." in textos


def test_endpoints_dictado_y_autenticacion(tmp_path: Path) -> None:
    estado = EstadoServidor(
        cache_dir=tmp_path / "cache",
        frases_path=tmp_path / "frases.json",
        diccionario_path=tmp_path / "diccionario.json",
        preferencias_path=tmp_path / "prefs.json",
        voces_dir=tmp_path / "voces",
        qwen_dir=tmp_path / ".venv-qwen",
        whisper_dir=tmp_path / ".venv-whisper",
    )
    app = crear_app(estado)
    client = TestClient(app)
    headers = {"X-VozChat-Token": estado.token}

    # Sin token → 401
    assert client.get("/api/dictado/estado").status_code == 401
    assert client.post("/api/dictado/iniciar", json={"idioma": "es"}).status_code == 401

    # Con token, aún no instalado
    r_est = client.get("/api/dictado/estado", headers=headers)
    assert r_est.status_code == 200
    assert r_est.json()["disponible"] is False

    r_ini = client.post("/api/dictado/iniciar", json={"idioma": "es"}, headers=headers)
    assert r_ini.status_code == 400

    r_prog = client.get("/api/dictado/progreso", headers=headers)
    assert r_prog.status_code == 200
    assert r_prog.json()["activo"] is False

    # Crear entorno falso y desinstalar por API
    _crear_venv_whisper_simulado(tmp_path)
    assert client.get("/api/dictado/estado", headers=headers).json()["disponible"] is False or dictado_disponible(
        estado.whisper_dir
    )
    r_des = client.post("/api/dictado/desinstalar", headers=headers)
    assert r_des.status_code == 200
    assert not estado.whisper_dir.exists()
