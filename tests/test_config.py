"""Pruebas unitarias para configuración, validación de texto y límite de tasa."""

import pytest

from vozchat.config import Configuracion, LimitadorTasa, validar_texto


def test_validar_texto_normaliza_espacios_y_caracteres_control():
    assert validar_texto("  Hola\x00 mundo\x1f  ") == "Hola mundo"


@pytest.mark.parametrize("entrada", ["", "   ", "\n\t"])
def test_validar_texto_rechaza_vacios(entrada):
    with pytest.raises(ValueError, match="vacío"):
        validar_texto(entrada)


def test_validar_texto_rechaza_no_str():
    with pytest.raises(ValueError, match="cadena"):
        validar_texto(123)  # type: ignore[arg-type]


def test_validar_texto_rechaza_longitud_excesiva():
    with pytest.raises(ValueError, match="máximo"):
        validar_texto("a" * 11, max_length=10)


def test_limitador_tasa_bloquea_exceso_en_un_segundo():
    limitador = LimitadorTasa(max_por_segundo=2)
    assert limitador.permitir(ahora=10.0) is True
    assert limitador.permitir(ahora=10.2) is True
    assert limitador.permitir(ahora=10.5) is False
    assert limitador.permitir(ahora=11.1) is True


def test_configuracion_desde_entorno(monkeypatch):
    monkeypatch.setenv("VOZCHAT_MAX_TEXT_LENGTH", "250")
    monkeypatch.setenv("VOZCHAT_RATE_LIMIT_PER_SEC", "5")
    monkeypatch.setenv("VOZCHAT_DEFAULT_VOICE", "es-ES-AlvaroNeural")

    cfg = Configuracion.desde_entorno()
    assert cfg.max_text_length == 250
    assert cfg.rate_limit_per_sec == 5
    assert cfg.default_voice == "es-ES-AlvaroNeural"
