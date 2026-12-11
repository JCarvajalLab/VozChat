"""Pruebas para diccionario de pronunciación personal y catálogo multiidioma de voces."""

from pathlib import Path

import numpy as np
from fastapi.testclient import TestClient

from vozchat import diccionario
from vozchat.config import Configuracion
from vozchat.servidor import EstadoServidor, crear_app
from vozchat.tts import edge


def test_aplicar_diccionario_palabra_completa_sin_recursion():
    reglas = {
        "gg": "yiyi",
        "wtf": "what the fuck",
        "a": "letra a",
    }
    assert diccionario.aplicar_diccionario("gg amigos", reglas) == "yiyi amigos"
    assert diccionario.aplicar_diccionario("GG!", reglas) == "yiyi!"
    # No reemplaza subcadenas dentro de otras palabras ni vuelve a reemplazar "yiyi"
    assert diccionario.aplicar_diccionario("egg wtf", reglas) == "egg what the fuck"


def test_guardar_y_cargar_diccionario_sanitiza(tmp_path: Path):
    ruta = tmp_path / "diccionario.json"
    guardado = diccionario.guardar_diccionario(
        ruta,
        {
            "  GG ": "yiyi",
            "": "ignorar",
            "ok": "vale",
        },
    )
    assert guardado == {"gg": "yiyi", "ok": "vale"}
    cargado = diccionario.cargar_diccionario(ruta)
    assert cargado == {"gg": "yiyi", "ok": "vale"}


def test_endpoints_diccionario_y_aplicacion_en_hablar(tmp_path: Path, monkeypatch):
    monkeypatch.setenv("VOZCHAT_CACHE", "0")
    sintetizados = []

    async def fake_sintetizar(texto, voz="es-MX-JorgeNeural", velocidad=1.0):
        sintetizados.append(texto)
        return b"mp3"

    monkeypatch.setattr("vozchat.servidor.sintetizar_mp3_async", fake_sintetizar)
    monkeypatch.setattr(
        "vozchat.servidor.decodificar_mp3",
        lambda _b: edge.AudioGenerado(muestras=np.ones(400, dtype=np.float32) * 0.1, frecuencia=24000),
    )

    estado = EstadoServidor(
        config=Configuracion(),
        token="tok-dic",
        salida_id=1,
        cache_dir=tmp_path / "cache",
        frases_path=tmp_path / "frases.json",
        diccionario_path=tmp_path / "diccionario.json",
        preferencias_path=tmp_path / "preferencias.json",
        voces_dir=tmp_path / "voces",
        qwen_dir=tmp_path / ".venv-qwen",
    )
    monkeypatch.setattr(estado.cola, "encolar", lambda _e: 0)
    client = TestClient(crear_app(estado=estado))

    res_get = client.get("/api/diccionario", headers={"X-VozChat-Token": "tok-dic"})
    assert res_get.status_code == 200
    assert "gg" in res_get.json()["reglas"]

    res_put = client.put(
        "/api/diccionario",
        json={"reglas": {"wtf": "what the fuck", "gg": "yiyi"}},
        headers={"X-VozChat-Token": "tok-dic"},
    )
    assert res_put.status_code == 200
    assert res_put.json()["reglas"] == {"wtf": "what the fuck", "gg": "yiyi"}

    res_hablar = client.post(
        "/api/hablar",
        json={"texto": "wtf amigos gg"},
        headers={"X-VozChat-Token": "tok-dic"},
    )
    assert res_hablar.status_code == 200
    # Sintetiza con reemplazos del diccionario pero el historial conserva el texto original
    assert sintetizados == ["what the fuck amigos yiyi"]
    assert res_hablar.json()["historial"][0]["texto"] == "wtf amigos gg"

    res_reset = client.post("/api/diccionario/restablecer", headers={"X-VozChat-Token": "tok-dic"})
    assert res_reset.status_code == 200
    assert res_reset.json()["reglas"] == diccionario.REGLAS_POR_DEFECTO


def test_voces_multiidioma_y_preferencias_idioma(tmp_path: Path, monkeypatch):
    voces_fake = [
        {"ShortName": "es-MX-JorgeNeural", "Gender": "Male", "Locale": "es-MX"},
        {"ShortName": "en-US-AndrewMultilingualNeural", "Gender": "Male", "Locale": "en-US"},
        {"ShortName": "ja-JP-NanamiNeural", "Gender": "Female", "Locale": "ja-JP"},
    ]

    async def fake_list_voices():
        return voces_fake

    monkeypatch.setattr(edge.edge_tts, "list_voices", fake_list_voices)
    monkeypatch.setenv("VOZCHAT_CACHE", "0")

    estado = EstadoServidor(
        config=Configuracion(),
        token="tok-lang",
        salida_id=1,
        cache_dir=tmp_path / "cache",
        preferencias_path=tmp_path / "preferencias.json",
        voces_dir=tmp_path / "voces",
        qwen_dir=tmp_path / ".venv-qwen",
    )
    client = TestClient(crear_app(estado=estado))

    r_en = client.get("/api/voces?filtro=en", headers={"X-VozChat-Token": "tok-lang"})
    assert r_en.status_code == 200
    assert [v["nombre"] for v in r_en.json()["voces"]] == ["en-US-AndrewMultilingualNeural"]

    r_multi = client.get("/api/voces?filtro=multilingual", headers={"X-VozChat-Token": "tok-lang"})
    assert r_multi.status_code == 200
    assert len(r_multi.json()["voces"]) == 1
    assert r_multi.json()["voces"][0]["multilingue"] is True

    r_all = client.get("/api/voces?filtro=todos", headers={"X-VozChat-Token": "tok-lang"})
    assert r_all.status_code == 200
    assert len(r_all.json()["voces"]) == 3

    r_cfg = client.post(
        "/api/config",
        json={"idioma_ui": "en", "filtro_voces": "en"},
        headers={"X-VozChat-Token": "tok-lang"},
    )
    assert r_cfg.status_code == 200
    assert r_cfg.json()["config"]["idioma_ui"] == "en"
    assert r_cfg.json()["config"]["filtro_voces"] == "en"

    # Al recargar EstadoServidor con el mismo preferencias_path, persiste idioma y filtro
    estado2 = EstadoServidor(
        config=Configuracion(),
        token="tok-lang",
        salida_id=1,
        cache_dir=tmp_path / "cache",
        preferencias_path=tmp_path / "preferencias.json",
        voces_dir=tmp_path / "voces",
        qwen_dir=tmp_path / ".venv-qwen",
    )
    assert estado2.idioma_ui == "en"
    assert estado2.filtro_voces == "en"


def test_buscar_python_real_ignora_windowsapps(tmp_path: Path, monkeypatch):
    import sys
    from vozchat import servidor

    winapps = tmp_path / "Microsoft" / "WindowsApps"
    winapps.mkdir(parents=True)
    stub = winapps / "python.exe"
    stub.write_text("stub", encoding="utf-8")

    monkeypatch.setattr(sys, "frozen", True, raising=False)
    monkeypatch.setenv("PATH", str(winapps))
    monkeypatch.setenv("LOCALAPPDATA", str(tmp_path / "NoAppData"))
    monkeypatch.setattr(servidor.shutil, "which", lambda _name: None)
    monkeypatch.setattr(servidor.Path, "is_file", lambda self: str(self).startswith(str(winapps)))

    assert servidor._buscar_python_real() is None
