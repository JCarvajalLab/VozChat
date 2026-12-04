"""Punto de entrada CLI (v0.1 Prueba de concepto) para VozChat."""

from __future__ import annotations

import argparse
import sys

from vozchat.audio.dispositivos import (
    VBCableNoEncontradoError,
    listar_dispositivos_salida,
    obtener_dispositivo_salida,
)
from vozchat.audio.reproductor import ErrorReproduccion, reproducir_pcm
from vozchat.config import Configuracion, LimitadorTasa, validar_texto
from vozchat.tts.edge import ErrorTTS, listar_voces_espanol, sintetizar_pcm

FRASE_PRUEBA = "Hola, esto es VozChat"


def _parsear_selector_dispositivo(valor: str | None) -> int | str | None:
    if valor is None:
        return None
    try:
        return int(valor)
    except ValueError:
        return valor


def hablar(
    texto: str,
    voz: str,
    dispositivo_indice: int,
    config: Configuracion,
    limitador: LimitadorTasa,
) -> None:
    """Valida, sintetiza y reproduce una frase por el dispositivo indicado."""
    texto_limpio = validar_texto(texto, max_length=config.max_text_length)
    if not limitador.permitir():
        raise ValueError("Demasiados mensajes seguidos. Espera un segundo.")

    audio = sintetizar_pcm(texto_limpio, voz=voz)
    reproducir_pcm(
        audio.muestras,
        frecuencia=audio.frecuencia,
        dispositivo=dispositivo_indice,
        bloquear=True,
    )


def _imprimir_dispositivos() -> int:
    dispositivos = listar_dispositivos_salida()
    if not dispositivos:
        print("No se detectaron dispositivos de salida de audio.")
        return 1
    print("Dispositivos de salida disponibles:")
    for dev in dispositivos:
        etiqueta = " [VB-CABLE]" if dev.es_vb_cable else ""
        print(f"  [{dev.indice}] {dev.nombre} ({dev.canales_salida} ch){etiqueta}")
    return 0


def _imprimir_voces() -> int:
    try:
        voces = listar_voces_espanol()
    except Exception as exc:  # noqa: BLE001
        print(f"No se pudieron obtener las voces de Edge TTS: {exc}", file=sys.stderr)
        return 1
    print("Voces en español disponibles (Edge TTS):")
    for voz in voces:
        print(f"  - {voz['nombre']} ({voz['genero']}, {voz['idioma']})")
    return 0


def construir_parser() -> argparse.ArgumentParser:
    """Construye el parser de argumentos CLI de VozChat v0.1."""
    parser = argparse.ArgumentParser(
        prog="vozchat",
        description="VozChat v0.1 — Escribe texto y reprodúcelo por VB-Cable (CABLE Input).",
    )
    parser.add_argument("--texto", help="Texto único a reproducir y salir.")
    parser.add_argument(
        "--probar",
        action="store_true",
        help=f"Reproduce la frase de prueba '{FRASE_PRUEBA}' y sale.",
    )
    parser.add_argument(
        "--voz",
        default=None,
        help="Nombre corto de la voz Edge TTS (ej. es-MX-DaliaNeural).",
    )
    parser.add_argument(
        "--dispositivo",
        default=None,
        help="Índice o nombre parcial del dispositivo de salida (por defecto: CABLE Input).",
    )
    parser.add_argument(
        "--listar-dispositivos",
        action="store_true",
        help="Muestra los dispositivos de salida disponibles y sale.",
    )
    parser.add_argument(
        "--listar-voces",
        action="store_true",
        help="Lista las voces en español disponibles en Edge TTS y sale.",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    """Ejecuta la prueba de concepto CLI de VozChat."""
    parser = construir_parser()
    args = parser.parse_args(argv)
    config = Configuracion.desde_entorno()
    voz_actual = args.voz or config.default_voice
    limitador = LimitadorTasa(max_por_segundo=config.rate_limit_per_sec)

    if args.listar_dispositivos:
        return _imprimir_dispositivos()
    if args.listar_voces:
        return _imprimir_voces()

    selector = _parsear_selector_dispositivo(args.dispositivo)
    try:
        dispositivo = obtener_dispositivo_salida(selector, palabra_cable=config.cable_keyword)
    except (VBCableNoEncontradoError, ValueError) as exc:
        print(f"Error de audio: {exc}", file=sys.stderr)
        return 1

    if args.probar or args.texto is not None:
        frase = FRASE_PRUEBA if args.probar else str(args.texto)
        try:
            hablar(frase, voz_actual, dispositivo.indice, config, limitador)
            print(f"Reproducido en [{dispositivo.indice}] {dispositivo.nombre}: {frase}")
            return 0
        except (ValueError, ErrorTTS, ErrorReproduccion) as exc:
            print(f"Error: {exc}", file=sys.stderr)
            return 1

    print("=== VozChat v0.1 (Prueba de concepto) ===")
    print(f"Salida activa: [{dispositivo.indice}] {dispositivo.nombre}")
    print(f"Voz actual: {voz_actual}")
    print("Escribe un mensaje y presiona Enter. Comandos: /probar, /voces, /voz <nombre>, /salir\n")

    while True:
        try:
            linea = input("VozChat> ")
        except (EOFError, KeyboardInterrupt):
            print("\nHasta luego.")
            return 0

        comando = linea.strip()
        if not comando:
            continue
        if comando == "/salir":
            print("Hasta luego.")
            return 0
        if comando == "/voces":
            _imprimir_voces()
            continue
        if comando.startswith("/voz "):
            nueva = comando[5:].strip()
            if nueva:
                voz_actual = nueva
                print(f"Voz cambiada a: {voz_actual}")
            continue
        if comando == "/probar":
            linea = FRASE_PRUEBA

        try:
            hablar(linea, voz_actual, dispositivo.indice, config, limitador)
        except (ValueError, ErrorTTS, ErrorReproduccion) as exc:
            print(f"Error: {exc}", file=sys.stderr)


if __name__ == "__main__":
    raise SystemExit(main())
