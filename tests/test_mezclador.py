"""Pruebas para captura de micrófonos y mezclador en vivo (Micrófono + TTS)."""

from types import SimpleNamespace

import numpy as np

from tests.test_servidor import _crear_cliente
from vozchat import servidor
from vozchat.audio import dispositivos
from vozchat.audio.dispositivos import DispositivoAudio
from vozchat.audio.mezclador import MezcladorMicrofono


def test_listar_dispositivos_entrada_filtra_vb_cable_y_wrappers(monkeypatch):
    fake_devices = [
        {"name": "Asignador de sonido Microsoft - Input", "max_input_channels": 2, "hostapi": 0, "default_samplerate": 44100},
        {"name": "Controlador primario de captura de sonido", "max_input_channels": 2, "hostapi": 1, "default_samplerate": 48000},
        {"name": "CABLE Output (VB-Audio Virtual Cable)", "max_input_channels": 2, "hostapi": 1, "default_samplerate": 48000},
        {"name": "Micrófono HyperX", "max_input_channels": 1, "hostapi": 1, "default_samplerate": 48000},
        {"name": "Micrófono HyperX", "max_input_channels": 1, "hostapi": 0, "default_samplerate": 48000},
        {"name": "Altavoces", "max_input_channels": 0, "max_output_channels": 2, "hostapi": 1, "default_samplerate": 48000},
    ]
    fake_sd = SimpleNamespace(
        query_devices=lambda: fake_devices,
        query_hostapis=lambda: [{"name": "MME"}, {"name": "Windows DirectSound"}],
        default=SimpleNamespace(device=(3, 5)),
    )
    monkeypatch.setattr(dispositivos, "sd", fake_sd)

    lista = dispositivos.listar_dispositivos_entrada(solo_principales=True)
    assert len(lista) == 2
    por_nombre = {d.nombre: d for d in lista}
    assert por_nombre["CABLE Output (VB-Audio Virtual Cable)"].es_vb_cable is True
    assert por_nombre["CABLE Output (VB-Audio Virtual Cable)"].es_virtual is True
    assert por_nombre["Micrófono HyperX"].es_virtual is False
    assert por_nombre["Micrófono HyperX"].es_predeterminado is True
    assert por_nombre["Micrófono HyperX"].canales_entrada == 1


def test_mezclador_mezcla_microfono_y_tts_y_respeta_silencio():
    mezclador = MezcladorMicrofono()
    mezclador._activo = True
    mezclador._frecuencia_salida = 48000
    mezclador._frecuencia_entrada = 48000

    # Sin silenciar: suma micrófono (0.2) + TTS (0.3) -> 0.5 y reporta nivel > 0
    mezclador._callback_entrada(np.full((4, 1), 0.2, dtype=np.float32), 4, None, None)
    assert mezclador.nivel_microfono() > 0.5
    mezclador._tts_audio = np.full((4, 2), 0.3, dtype=np.float32)
    mezclador._tts_pos = 0

    salida = np.zeros((4, 2), dtype=np.float32)
    mezclador.mezclar_bloque(salida, 4)
    assert np.allclose(salida, 0.5, atol=1e-5)

    # Al silenciar el micrófono: corta entrada y nivel a 0, pero el TTS (0.3) sigue saliendo
    assert mezclador.establecer_silencio(True) is True
    assert mezclador.nivel_microfono() == 0.0
    mezclador._callback_entrada(np.full((4, 1), 0.2, dtype=np.float32), 4, None, None)
    mezclador._tts_audio = np.full((4, 2), 0.3, dtype=np.float32)
    mezclador._tts_pos = 0

    salida_mute = np.zeros((4, 2), dtype=np.float32)
    mezclador.mezclar_bloque(salida_mute, 4)
    assert np.allclose(salida_mute, 0.3, atol=1e-5)


def test_endpoints_config_y_estado_con_mezclador(monkeypatch, tmp_path):
    client, estado = _crear_cliente(monkeypatch, tmp_path=tmp_path)
    headers = {"X-VozChat-Token": estado.token}

    monkeypatch.setattr(
        servidor,
        "listar_dispositivos_entrada",
        lambda solo_principales=True: [
            DispositivoAudio(
                indice=5,
                nombre="Micrófono HyperX",
                canales_salida=0,
                canales_entrada=1,
                frecuencia_defecto=48000.0,
                es_predeterminado=True,
            )
        ],
    )

    llamadas = []
    monkeypatch.setattr(
        estado.mezclador,
        "iniciar",
        lambda mic_id, out_id: (
            llamadas.append(("iniciar", mic_id, out_id)),
            setattr(estado.mezclador, "_activo", True),
        ),
    )
    monkeypatch.setattr(
        estado.mezclador,
        "detener",
        lambda: (
            llamadas.append(("detener",)),
            setattr(estado.mezclador, "_activo", False),
        ),
    )

    est = client.get("/api/estado", headers=headers)
    assert est.status_code == 200
    assert est.json()["microfonos"][0]["nombre"] == "Micrófono HyperX"

    act = client.post("/api/config", json={"microfono_id": 5}, headers=headers)
    assert act.status_code == 200
    assert act.json()["config"]["microfono_id"] == 5
    assert act.json()["config"]["mezclador_activo"] is True

    assert client.get("/api/microfono/nivel").status_code == 401
    estado.mezclador._nivel_mic = 0.72
    nivel_resp = client.get("/api/microfono/nivel", headers=headers)
    assert nivel_resp.status_code == 200
    assert nivel_resp.json() == {"activo": True, "silenciado": False, "nivel": 0.72}

    mute = client.post(
        "/api/config", json={"microfono_silenciado": True}, headers=headers
    )
    assert mute.status_code == 200
    assert mute.json()["config"]["microfono_silenciado"] is True
    assert estado.mezclador.esta_silenciado() is True

    off = client.post(
        "/api/config", json={"desactivar_microfono": True}, headers=headers
    )
    assert off.status_code == 200
    assert off.json()["config"]["microfono_id"] is None
    assert off.json()["config"]["mezclador_activo"] is False
    assert llamadas[0][:2] == ("iniciar", 5)
    assert ("detener",) in llamadas
