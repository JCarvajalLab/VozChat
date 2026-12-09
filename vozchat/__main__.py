"""Punto de entrada principal de VozChat (ventana pywebview, servidor web o CLI)."""

from __future__ import annotations

import argparse
import os
import socket
import sys
import threading
import time

import uvicorn

from vozchat.atajos import GestorAtajoGlobal
from vozchat.audio.dispositivos import (
    VBCableNoEncontradoError,
    listar_dispositivos_salida,
    obtener_dispositivo_salida,
)
from vozchat.audio.reproductor import ErrorReproduccion, reproducir_pcm
from vozchat.config import Configuracion, LimitadorTasa, validar_texto
from vozchat.rutas import directorio_datos
from vozchat.servidor import EstadoServidor, crear_app
from vozchat.tts.edge import ErrorTTS, listar_voces_espanol, sintetizar_pcm
from vozchat.tts.qwen import detener_worker_qwen

FRASE_PRUEBA = "Hola, esto es VozChat"


def _parsear_selector_dispositivo(valor: str | None) -> int | str | None:
    if valor is None:
        return None
    try:
        return int(valor)
    except ValueError:
        return valor


def _puerto_libre() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.bind(("127.0.0.1", 0))
        return int(sock.getsockname()[1])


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


def _ejecutar_cli(args: argparse.Namespace, config: Configuracion) -> int:
    voz_actual = args.voz or config.default_voice
    limitador = LimitadorTasa(max_por_segundo=config.rate_limit_per_sec)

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

    print("=== VozChat CLI ===")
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


def _ejecutar_ventana(solo_web: bool = False, puerto: int | None = None) -> int:
    estado = EstadoServidor()
    app = crear_app(estado)
    puerto_real = puerto or int(os.getenv("VOZCHAT_PORT", "0")) or _puerto_libre()
    url = f"http://127.0.0.1:{puerto_real}"

    if solo_web:
        print(f"VozChat escuchando en {url} (solo local 127.0.0.1)")
        uvicorn.run(
            app,
            host="127.0.0.1",
            port=puerto_real,
            log_level="warning",
            log_config=None,
        )
        return 0

    servidor = uvicorn.Server(
        uvicorn.Config(
            app,
            host="127.0.0.1",
            port=puerto_real,
            log_level="warning",
            log_config=None,
        )
    )
    hilo = threading.Thread(target=servidor.run, daemon=True)
    hilo.start()

    for _ in range(40):
        if servidor.started:
            break
        time.sleep(0.05)

    try:
        import webview
    except Exception:  # noqa: BLE001
        print(f"pywebview no disponible; abre manualmente {url}", file=sys.stderr)
        hilo.join()
        return 0

    ventana = webview.create_window(
        "VozChat — Habla por VB-Cable",
        url,
        width=980,
        height=780,
        resizable=False,
        frameless=True,
        easy_drag=False,
        on_top=estado.siempre_visible,
    )
    estado.on_top_callback = lambda val: setattr(ventana, "on_top", bool(val))
    estado.minimizar_callback = lambda: ventana.minimize()
    estado.salir_callback = lambda: ventana.destroy()

    def _elegir_ruta_qwen() -> str | None:
        resultado = ventana.create_file_dialog(
            webview.FileDialog.SAVE,
            directory=str(directorio_datos()),
            save_filename="instalar_qwen.bat",
            file_types=("Script de Windows (*.bat)",),
        )
        if not resultado:
            return None
        return str(resultado[0] if isinstance(resultado, (list, tuple)) else resultado)

    estado.elegir_ruta_qwen_callback = _elegir_ruta_qwen

    def _elegir_carpeta_voz() -> str | None:
        resultado = ventana.create_file_dialog(
            webview.FileDialog.FOLDER,
            directory=str(directorio_datos()),
        )
        if not resultado:
            return None
        return str(resultado[0] if isinstance(resultado, (list, tuple)) else resultado)

    estado.elegir_carpeta_voz_callback = _elegir_carpeta_voz

    def _elegir_archivos_voz() -> list[str]:
        resultado = ventana.create_file_dialog(
            webview.FileDialog.OPEN,
            directory=str(directorio_datos()),
            allow_multiple=True,
            file_types=("Modelos de voz (*.pth;*.index;*.onnx;*.json)",),
        )
        if not resultado:
            return []
        if isinstance(resultado, (list, tuple)):
            return [str(r) for r in resultado]
        return [str(resultado)]

    estado.elegir_archivos_voz_callback = _elegir_archivos_voz

    def _enfocar_ventana() -> None:
        try:
            ventana.restore()
            ventana.show()
            ventana.evaluate_js("document.getElementById('texto-input')?.focus()")
        except Exception:  # noqa: BLE001
            pass

    atajo = GestorAtajoGlobal(_enfocar_ventana)
    estado.atajo_activo = atajo.iniciar()
    try:
        webview.start()
    finally:
        atajo.detener()
        estado.mezclador.detener()
        detener_worker_qwen()
        servidor.should_exit = True
        servidor.force_exit = True
        if getattr(sys, "frozen", False):
            os._exit(0)
    return 0


def construir_parser() -> argparse.ArgumentParser:
    """Construye el parser de argumentos de VozChat."""
    parser = argparse.ArgumentParser(
        prog="vozchat",
        description="VozChat — Escribe texto y reprodúcelo por VB-Cable (CABLE Input).",
    )
    parser.add_argument("--cli", action="store_true", help="Inicia en modo consola interactiva.")
    parser.add_argument("--web", action="store_true", help="Inicia solo el servidor web local.")
    parser.add_argument("--puerto", type=int, default=None, help="Puerto local en 127.0.0.1.")
    parser.add_argument("--texto", help="Texto único a reproducir por consola y salir.")
    parser.add_argument(
        "--probar",
        action="store_true",
        help=f"Reproduce la frase de prueba '{FRASE_PRUEBA}' por consola y sale.",
    )
    parser.add_argument("--voz", default=None, help="Nombre corto de la voz Edge TTS.")
    parser.add_argument(
        "--dispositivo",
        default=None,
        help="Índice o nombre parcial del dispositivo de salida.",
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
    """Ejecuta VozChat en modo ventana (por defecto), web o CLI."""
    parser = construir_parser()
    args = parser.parse_args(argv)
    config = Configuracion.desde_entorno()

    if args.listar_dispositivos:
        return _imprimir_dispositivos()
    if args.listar_voces:
        return _imprimir_voces()
    if args.cli or args.probar or args.texto is not None:
        return _ejecutar_cli(args, config)

    return _ejecutar_ventana(solo_web=args.web, puerto=args.puerto)


if __name__ == "__main__":
    raise SystemExit(main())
