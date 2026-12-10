"""Pruebas unitarias para caché, frases rápidas, cola, siempre visible y respaldo Piper."""

from types import SimpleNamespace

import numpy as np

from vozchat import servidor
from vozchat.cache import CacheAudio
from vozchat.cola import ColaMensajes, ElementoCola
from vozchat.diagnostico import ejecutar_diagnostico
from vozchat.frases import FRASES_POR_DEFECTO, cargar_frases_rapidas, guardar_frases_rapidas
from vozchat.tts.edge import AudioGenerado, ErrorTTS
from tests.test_servidor import _crear_cliente


def test_cache_audio_memoria_y_disco(tmp_path):
    cache = CacheAudio(habilitada=True, max_memoria=2, directorio=tmp_path / "cache")
    clave = cache.construir_clave("edge", "es-MX-DaliaNeural", 1.0, "hola")
    audio = AudioGenerado(muestras=np.array([0.1, 0.2], dtype=np.float32), frecuencia=24000)

    cache.guardar(clave, audio)
    assert cache.obtener(clave) is not None

    cache.limpiar()
    recuperado = cache.obtener(clave)
    assert recuperado is not None
    assert recuperado.frecuencia == 24000
    assert np.allclose(recuperado.muestras, audio.muestras)


def test_frases_rapidas_carga_defecto_y_persiste_sin_duplicados(tmp_path):
    ruta = tmp_path / "frases.json"
    assert cargar_frases_rapidas(ruta) == FRASES_POR_DEFECTO

    guardadas = guardar_frases_rapidas(ruta, ["  gg  ", "GG", "", "espera"])
    assert guardadas == ["gg", "espera"]
    assert cargar_frases_rapidas(ruta) == ["gg", "espera"]


def test_servidor_restablecer_frases_rapidas(monkeypatch, tmp_path):
    from tests.test_servidor import _crear_cliente

    client, estado = _crear_cliente(monkeypatch, tmp_path=tmp_path)
    headers = {"X-VozChat-Token": estado.token}
    client.put("/api/frases", json={"frases": ["custom"]}, headers=headers)

    r = client.post("/api/frases/restablecer", headers=headers)
    assert r.status_code == 200
    assert r.json()["frases"] == FRASES_POR_DEFECTO


def test_cola_mensajes_reproduce_en_orden(monkeypatch):
    import vozchat.cola as cola_mod

    orden = []
    monkeypatch.setattr(
        cola_mod,
        "reproducir_pcm",
        lambda muestras, frecuencia, **kw: orden.append(int(muestras[0])),
    )
    monkeypatch.setattr(cola_mod, "detener_reproduccion", lambda: None)

    cola = ColaMensajes()
    cola.encolar(ElementoCola(AudioGenerado(np.array([1.0], dtype=np.float32), 24000), 1, 1.0, None))
    cola.encolar(ElementoCola(AudioGenerado(np.array([2.0], dtype=np.float32), 24000), 1, 1.0, None))
    cola._cola.join()

    assert orden == [1, 2]


def test_diagnostico_sin_internet_con_piper_marca_amarillo():
    res = ejecutar_diagnostico(
        dispositivo_salida_id=None,
        dispositivo_monitor_id=None,
        edge_tts_ok=False,
        dispositivos=[],
        piper_ok=True,
    )
    motor = next(item for item in res["items"] if item["id"] == "motor_tts")
    assert motor["estado"] == "amarillo"
    assert "Piper" in motor["mensaje"]


def test_servidor_frases_cache_siempre_visible_y_respaldo_piper(monkeypatch, tmp_path):
    client, estado = _crear_cliente(monkeypatch, tmp_path=tmp_path)
    estado.limitador.max_por_segundo = 20
    headers = {"X-VozChat-Token": estado.token}

    on_top_eventos = []
    estado.on_top_callback = lambda val: on_top_eventos.append(val)

    cfg = client.post("/api/config", json={"siempre_visible": True}, headers=headers)
    assert cfg.status_code == 200
    assert cfg.json()["config"]["siempre_visible"] is True
    assert on_top_eventos == [True]

    put_frases = client.put("/api/frases", json={"frases": ["hola", "gg"]}, headers=headers)
    assert put_frases.status_code == 200
    assert put_frases.json()["frases"] == ["hola", "gg"]

    primera = client.post("/api/hablar", json={"texto": "gg"}, headers=headers)
    segunda = client.post("/api/hablar", json={"texto": "gg"}, headers=headers)
    assert primera.json()["desde_cache"] is False
    assert segunda.json()["desde_cache"] is True

    async def fallar_edge(*args, **kwargs):
        raise ErrorTTS("Sin internet")

    monkeypatch.setattr(servidor, "sintetizar_mp3_async", fallar_edge)
    monkeypatch.setattr(servidor, "piper_disponible", lambda *a, **kw: True)
    monkeypatch.setattr(
        servidor,
        "sintetizar_piper_pcm",
        lambda texto, velocidad=1.0, directorios=None: AudioGenerado(
            np.ones(20, dtype=np.float32), 22050
        ),
    )

    offline = client.post("/api/hablar", json={"texto": "modo offline"}, headers=headers)
    assert offline.status_code == 200
    assert offline.json()["motor"] == "piper"
