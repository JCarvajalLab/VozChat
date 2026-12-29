"""Pruebas del módulo de dictado por voz (faster-whisper), diagnóstico y API."""

from __future__ import annotations

from pathlib import Path
from unittest.mock import patch

import numpy as np
from fastapi.testclient import TestClient

from vozchat.audio.dictado import (
    GestorDictado,
    _normalizar_para_whisper,
    aplicar_enfasis_por_volumen,
    dictado_disponible,
    estado_instalacion_dictado,
)
from vozchat.diagnostico import ejecutar_diagnostico
from vozchat.rutas import carpeta_whisper, ruta_worker_whisper
from vozchat.servidor import EstadoServidor, crear_app


def _crear_venv_whisper_simulado(base: Path) -> Path:
    import sys

    venv = base / ".venv-whisper"
    if sys.platform == "win32":
        py = venv / "Scripts" / "python.exe"
        pkg = venv / "Lib" / "site-packages" / "faster_whisper"
    else:
        py = venv / "bin" / "python"
        pkg = venv / "lib" / "python3.11" / "site-packages" / "faster_whisper"
    py.parent.mkdir(parents=True, exist_ok=True)
    py.write_bytes(b"fake")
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

    (creado / ".instalando").write_text("1", encoding="utf-8")
    assert not dictado_disponible(creado)


def test_enfasis_por_volumen() -> None:
    assert aplicar_enfasis_por_volumen("hola mundo.", 0.05, 0.2) == "hola mundo."
    assert aplicar_enfasis_por_volumen("hola mundo.", 0.25, 0.95) == "¡hola mundo!"
    assert aplicar_enfasis_por_volumen("¿cómo estás?", 0.25, 0.95) == "¿cómo estás?"
    assert aplicar_enfasis_por_volumen("¡ya voy!", 0.25, 0.95) == "¡ya voy!"


def test_worker_emitir_usa_json_ascii_seguro() -> None:
    import io
    import json

    from vozchat.audio import _whisper_worker

    buf = io.StringIO()
    texto_es = "¿Cómo estás? ¡Qué árbol tan rápido, niño!"
    orig = _whisper_worker._PROTO_OUT
    try:
        _whisper_worker._PROTO_OUT = buf
        _whisper_worker._emitir({"ok": True, "texto": texto_es})
    finally:
        _whisper_worker._PROTO_OUT = orig

    crudo = buf.getvalue()
    # Debe ser ASCII puro (sin bytes 0xe1 que fallen en cp1252) y decodificar idéntico
    crudo.encode("ascii")
    assert json.loads(crudo)["texto"] == texto_es


def test_worker_prompt_puntuacion() -> None:
    from vozchat.audio._whisper_worker import _prompt_puntuacion

    prompt_es = _prompt_puntuacion("es")
    assert "¿" in prompt_es and "?" in prompt_es and "," in prompt_es and "." in prompt_es
    assert "gankeen" in prompt_es and "bot" in prompt_es
    prompt_auto = _prompt_puntuacion(None)
    assert prompt_auto == prompt_es
    prompt_en = _prompt_puntuacion("en")
    assert "?" in prompt_en and "," in prompt_en and "gank" in prompt_en
    prompt_custom = _prompt_puntuacion("es", ["gg", "peeker", "Peeker", "roshan", ""])
    assert "peeker" in prompt_custom and "roshan" in prompt_custom
    assert prompt_custom.lower().count("peeker") == 1
    assert prompt_custom.lower().count("gg") == 1


def test_normalizar_microfono_bajo() -> None:
    bajo = np.full(1000, 0.02, dtype=np.float32)
    norm = _normalizar_para_whisper(bajo)
    assert float(np.max(np.abs(norm))) > 0.2

    silencio = np.zeros(1000, dtype=np.float32)
    assert float(np.max(np.abs(_normalizar_para_whisper(silencio)))) == 0.0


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
    assert "C:/" not in item_es["mensaje"] and ".venv-" not in item_es["mensaje"]

    res_on_en = ejecutar_diagnostico(
        dispositivo_salida_id=None,
        dispositivo_monitor_id=None,
        edge_tts_ok=True,
        dispositivos=[],
        qwen_info={"disponible": True, "ruta_instalacion": "C:/VozChat/.venv-qwen", "voces": []},
        dictado_info={"disponible": True, "ruta_instalacion": "C:/VozChat/.venv-whisper", "modelo": "small"},
        idioma="en",
    )
    item_en = next(i for i in res_on_en["items"] if i["id"] == "dictado")
    assert item_en["estado"] == "verde"
    assert item_en["accion"] is None
    assert "Ready" in item_en["mensaje"]
    assert "C:/" not in item_en["mensaje"] and ".venv-" not in item_en["mensaje"]
    item_qwen = next(i for i in res_on_en["items"] if i["id"] == "qwen")
    assert "C:/" not in item_qwen["mensaje"] and ".venv-" not in item_qwen["mensaje"]


def test_gestor_dictado_tres_ciclos_consecutivos_y_48khz(tmp_path: Path) -> None:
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
    respuestas = iter(["primera frase.", "segunda frase, con pausa.", "tercera frase."])

    with (
        patch("vozchat.audio.dictado._precalentar_worker"),
        patch("vozchat.audio.dictado._transcribir_wav_worker", side_effect=lambda *_, **__: next(respuestas)),
    ):
        for esperado in ("primera frase.", "segunda frase, con pausa.", "tercera frase."):
            st_ini = gestor.iniciar(whisper_dir=venv, idioma="es", mezclador=mezclador)
            assert st_ini["escuchando"] is True
            assert st_ini["texto_parcial"] == ""
            assert mezclador.silenciado is True
            assert mezclador.tap is not None

            # Voz suave a 48 kHz + pausa + voz suave
            mezclador.tap(np.full(12000, 0.008, dtype=np.float32), 48000)
            mezclador.tap(np.zeros(24000, dtype=np.float32), 48000)
            mezclador.tap(np.full(12000, 0.009, dtype=np.float32), 48000)

            st_fin = gestor.detener(mezclador=mezclador)
            assert st_fin["escuchando"] is False
            assert st_fin["procesando"] is False
            assert st_fin["texto"] == esperado
            assert st_fin["textos"] == [esperado]
            assert st_fin["texto_parcial"] == ""
            assert mezclador.silenciado is False
            assert mezclador.tap is None


def test_gestor_dictado_entrega_texto_parcial_en_vivo(tmp_path: Path) -> None:
    venv = _crear_venv_whisper_simulado(tmp_path)
    gestor = GestorDictado()

    with (
        patch("vozchat.audio.dictado._precalentar_worker"),
        patch("vozchat.audio.dictado._transcribir_wav_worker", return_value="hola en vivo"),
    ):
        gestor._escuchando = True
        gestor._whisper_dir = venv
        gestor._texto_parcial = "hola en vivo"
        st_live = gestor.consumir_estado(venv)
        assert st_live["escuchando"] is True
        assert st_live["texto_parcial"] == "hola en vivo"

        # Al detener limpia texto_parcial y devuelve texto final
        gestor._bloques_grabacion = [np.full(8000, 0.05, dtype=np.float32)]
        gestor._muestras_grabadas = 8000
        st_fin = gestor.detener()
        assert st_fin["texto_parcial"] == ""
        assert st_fin["texto"] == "hola en vivo"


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

    assert client.get("/api/dictado/estado").status_code == 401
    assert client.post("/api/dictado/iniciar", json={"idioma": "es"}).status_code == 401

    r_est = client.get("/api/dictado/estado", headers=headers)
    assert r_est.status_code == 200
    assert r_est.json()["disponible"] is False

    r_ini = client.post("/api/dictado/iniciar", json={"idioma": "es"}, headers=headers)
    assert r_ini.status_code == 400

    r_prog = client.get("/api/dictado/progreso", headers=headers)
    assert r_prog.status_code == 200
    assert r_prog.json()["activo"] is False

    _crear_venv_whisper_simulado(tmp_path)
    assert client.get("/api/dictado/estado", headers=headers).json()["disponible"] is True
    r_des = client.post("/api/dictado/desinstalar", headers=headers)
    assert r_des.status_code == 200
    assert not estado.whisper_dir.exists()


def test_version_1_5_0() -> None:
    from vozchat import __version__

    assert __version__ == "1.5.0"


def test_preferencia_hablar_al_dictar_persiste(tmp_path: Path) -> None:
    prefs = tmp_path / "prefs.json"
    estado = EstadoServidor(
        cache_dir=tmp_path / "cache",
        frases_path=tmp_path / "frases.json",
        diccionario_path=tmp_path / "diccionario.json",
        preferencias_path=prefs,
        voces_dir=tmp_path / "voces",
        qwen_dir=tmp_path / ".venv-qwen",
        whisper_dir=tmp_path / ".venv-whisper",
    )
    app = crear_app(estado)
    client = TestClient(app)
    headers = {"X-VozChat-Token": estado.token}

    assert estado.hablar_al_dictar is False
    r = client.post("/api/config", json={"hablar_al_dictar": True}, headers=headers)
    assert r.status_code == 200
    assert r.json()["config"]["hablar_al_dictar"] is True

    estado_recargado = EstadoServidor(
        cache_dir=tmp_path / "cache",
        frases_path=tmp_path / "frases.json",
        diccionario_path=tmp_path / "diccionario.json",
        preferencias_path=prefs,
        voces_dir=tmp_path / "voces",
        qwen_dir=tmp_path / ".venv-qwen",
        whisper_dir=tmp_path / ".venv-whisper",
    )
    assert estado_recargado.hablar_al_dictar is True


def test_previsualizar_solo_local_y_comparte_cache(tmp_path: Path) -> None:
    from vozchat.audio.dispositivos import DispositivoAudio
    from vozchat.tts.edge import AudioGenerado

    audio_fake = AudioGenerado(muestras=np.full(1600, 0.2, dtype=np.float32), frecuencia=24000)
    dispositivos = [
        DispositivoAudio(
            indice=1,
            nombre="CABLE Input (VB-Audio Virtual Cable)",
            canales_salida=2,
            frecuencia_defecto=48000.0,
            es_vb_cable=True,
            es_virtual=True,
            es_predeterminado=False,
        ),
        DispositivoAudio(
            indice=2,
            nombre="Audifonos USB",
            canales_salida=2,
            frecuencia_defecto=48000.0,
            es_vb_cable=False,
            es_virtual=False,
            es_predeterminado=True,
        ),
    ]

    estado = EstadoServidor(
        cache_dir=tmp_path / "cache",
        frases_path=tmp_path / "frases.json",
        diccionario_path=tmp_path / "diccionario.json",
        preferencias_path=tmp_path / "prefs.json",
        voces_dir=tmp_path / "voces",
        qwen_dir=tmp_path / ".venv-qwen",
        whisper_dir=tmp_path / ".venv-whisper",
        salida_id=1,
    )
    app = crear_app(estado)
    client = TestClient(app)
    headers = {"X-VozChat-Token": estado.token}

    reproducido_en: list[int | None] = []

    def fake_reproducir(muestras, frecuencia, dispositivo=None, **_kwargs):
        reproducido_en.append(dispositivo)

    async def fake_sintetizar(*_args, **_kwargs):
        return b"mp3"

    with (
        patch("vozchat.servidor.listar_dispositivos_salida", return_value=dispositivos),
        patch("vozchat.servidor.sintetizar_mp3_async", side_effect=fake_sintetizar),
        patch("vozchat.servidor.decodificar_mp3", return_value=audio_fake),
        patch("vozchat.servidor.reproducir_pcm", side_effect=fake_reproducir),
        patch.object(estado.cola, "encolar", return_value=0) as mock_encolar,
    ):
        r_prev = client.post("/api/previsualizar", json={"texto": "prueba local"}, headers=headers)
        assert r_prev.status_code == 200
        data_prev = r_prev.json()
        assert data_prev["ok"] is True
        assert data_prev["dispositivo"] == "Audifonos USB"
        assert len(estado.historial) == 0
        mock_encolar.assert_not_called()

        # Esperar hilo de previsualización
        import time

        for _ in range(20):
            if reproducido_en:
                break
            time.sleep(0.05)
        assert reproducido_en == [2]

        # Al pulsar Hablar inmediatamente después, reutiliza caché SHA-256
        r_hab = client.post("/api/hablar", json={"texto": "prueba local"}, headers=headers)
        assert r_hab.status_code == 200
        assert r_hab.json()["desde_cache"] is True
        mock_encolar.assert_called_once()

    # Si solo existe VB-Cable, rechaza con 400 para nunca filtrar al micrófono virtual
    with patch("vozchat.servidor.listar_dispositivos_salida", return_value=[dispositivos[0]]):
        r_err = client.post("/api/previsualizar", json={"texto": "prueba"}, headers=headers)
        assert r_err.status_code == 400


def test_qwen_auto_transcribir_guarda_txt(tmp_path: Path) -> None:
    voces_dir = tmp_path / "voces"
    voces_dir.mkdir(parents=True, exist_ok=True)
    clip = voces_dir / "mi_voz.wav"
    clip.write_bytes(b"RIFFfake")
    venv = _crear_venv_whisper_simulado(tmp_path)

    estado = EstadoServidor(
        cache_dir=tmp_path / "cache",
        frases_path=tmp_path / "frases.json",
        diccionario_path=tmp_path / "diccionario.json",
        preferencias_path=tmp_path / "prefs.json",
        voces_dir=voces_dir,
        qwen_dir=tmp_path / ".venv-qwen",
        whisper_dir=venv,
    )
    app = crear_app(estado)
    client = TestClient(app)
    headers = {"X-VozChat-Token": estado.token}

    with patch("vozchat.servidor.transcribir_archivo_audio", return_value="Hola, ¿cómo estás?"):
        r = client.post("/api/qwen/auto-transcribir", json={"nombre_voz": "mi_voz"}, headers=headers)
        assert r.status_code == 200
        assert r.json()["ref_text"] == "Hola, ¿cómo estás?"

    assert (voces_dir / "mi_voz.txt").read_text(encoding="utf-8") == "Hola, ¿cómo estás?"
