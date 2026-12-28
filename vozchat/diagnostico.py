"""Panel de estado (diagnóstico) para VozChat."""

from __future__ import annotations

from dataclasses import asdict, dataclass

from vozchat.audio.dispositivos import (
    DispositivoAudio,
    buscar_vb_cable,
    listar_dispositivos_salida,
)
from vozchat.tts.qwen import formatear_mensaje_gpu

URL_DESCARGA_VBCABLE = "https://vb-audio.com/Cable/"


@dataclass(frozen=True)
class ItemDiagnostico:
    """Representa una fila del Panel de estado."""

    id: str
    titulo: str
    estado: str  # "verde" | "amarillo" | "rojo" | "neutro" | "info"
    mensaje: str
    accion: str | None = None
    url: str | None = None


def ejecutar_diagnostico(
    dispositivo_salida_id: int | None,
    dispositivo_monitor_id: int | None,
    edge_tts_ok: bool,
    dispositivos: list[DispositivoAudio] | None = None,
    piper_ok: bool = False,
    qwen_info: dict[str, object] | None = None,
    microfono_nombre: str | None = None,
    microfono_silenciado: bool = False,
    dictado_info: dict[str, object] | None = None,
    idioma: str = "es",
) -> dict[str, object]:
    """Evalúa el estado de VB-Cable, salida, motor de voz y monitoreo."""
    en = idioma == "en"
    def tx(es_txt: str, en_txt: str) -> str:
        return en_txt if en else es_txt

    lista = listar_dispositivos_salida() if dispositivos is None else dispositivos
    cable = buscar_vb_cable(lista)
    por_id = {dev.indice: dev for dev in lista}

    items: list[ItemDiagnostico] = []

    if cable is not None:
        items.append(
            ItemDiagnostico(
                id="vb_cable",
                titulo=tx("VB-Cable instalado", "VB-Cable installed"),
                estado="verde",
                mensaje=tx(f"Detectado: {cable.nombre}", f"Detected: {cable.nombre}"),
            )
        )
    else:
        items.append(
            ItemDiagnostico(
                id="vb_cable",
                titulo=tx("VB-Cable instalado", "VB-Cable installed"),
                estado="rojo",
                mensaje=tx(
                    "No tienes VB-Cable instalado. Instálalo y reinicia Windows.",
                    "VB-Cable is not installed. Install it and restart Windows.",
                ),
                accion="descargar_vbcable",
                url=URL_DESCARGA_VBCABLE,
            )
        )

    seleccionado = por_id.get(dispositivo_salida_id) if dispositivo_salida_id is not None else None
    if seleccionado is not None and seleccionado.es_vb_cable:
        items.append(
            ItemDiagnostico(
                id="salida",
                titulo=tx("Salida configurada", "Output configured"),
                estado="verde",
                mensaje=tx(f"Saliendo por {seleccionado.nombre}", f"Routing to {seleccionado.nombre}"),
            )
        )
    elif seleccionado is not None and cable is not None:
        items.append(
            ItemDiagnostico(
                id="salida",
                titulo=tx("Salida configurada", "Output configured"),
                estado="amarillo",
                mensaje=tx(
                    f"La voz está saliendo por '{seleccionado.nombre}'.",
                    f"Audio is currently routed to '{seleccionado.nombre}'.",
                ),
                accion="usar_cable_input",
            )
        )
    elif cable is not None:
        items.append(
            ItemDiagnostico(
                id="salida",
                titulo=tx("Salida configurada", "Output configured"),
                estado="amarillo",
                mensaje=tx(
                    "No hay salida seleccionada. Selecciona CABLE Input.",
                    "No output selected. Choose CABLE Input.",
                ),
                accion="usar_cable_input",
            )
        )
    else:
        items.append(
            ItemDiagnostico(
                id="salida",
                titulo=tx("Salida configurada", "Output configured"),
                estado="rojo",
                mensaje=tx(
                    "Sin dispositivo CABLE Input disponible.",
                    "No CABLE Input device available.",
                ),
            )
        )

    if edge_tts_ok:
        extra = tx(" (respaldo offline Piper listo)", " (Piper offline fallback ready)") if piper_ok else ""
        items.append(
            ItemDiagnostico(
                id="motor_tts",
                titulo=tx("Motor de voz", "Voice engine"),
                estado="verde",
                mensaje=tx(f"Edge TTS responde correctamente{extra}.", f"Edge TTS is responding properly{extra}."),
            )
        )
    elif piper_ok:
        items.append(
            ItemDiagnostico(
                id="motor_tts",
                titulo=tx("Motor de voz", "Voice engine"),
                estado="amarillo",
                mensaje=tx("Sin internet: usando voz offline (Piper).", "Offline: using Piper local voice."),
            )
        )
    else:
        items.append(
            ItemDiagnostico(
                id="motor_tts",
                titulo=tx("Motor de voz", "Voice engine"),
                estado="rojo",
                mensaje=tx(
                    "Edge TTS no responde y no hay modelo Piper (.onnx) en voces/.",
                    "Edge TTS is unreachable and no Piper (.onnx) model was found in voces/.",
                ),
            )
        )

    monitor = por_id.get(dispositivo_monitor_id) if dispositivo_monitor_id is not None else None
    if monitor is not None:
        items.append(
            ItemDiagnostico(
                id="escucharme",
                titulo=tx("Escucharme (opcional)", "Monitor (optional)"),
                estado="verde",
                mensaje=tx(f"Audífonos: {monitor.nombre}", f"Headphones: {monitor.nombre}"),
            )
        )
    else:
        items.append(
            ItemDiagnostico(
                id="escucharme",
                titulo=tx("Escucharme (opcional)", "Monitor (optional)"),
                estado="neutro",
                mensaje=tx("Desactivado", "Disabled"),
            )
        )

    if microfono_nombre:
        if microfono_silenciado:
            items.append(
                ItemDiagnostico(
                    id="microfono",
                    titulo=tx("Puente de micrófono", "Microphone bridge"),
                    estado="info",
                    mensaje=tx(
                        f"Silenciado ({microfono_nombre}); solo sale TTS por VB-Cable.",
                        f"Muted ({microfono_nombre}); only TTS goes to VB-Cable.",
                    ),
                )
            )
        else:
            items.append(
                ItemDiagnostico(
                    id="microfono",
                    titulo=tx("Puente de micrófono", "Microphone bridge"),
                    estado="verde",
                    mensaje=tx(
                        f"Activo ({microfono_nombre} + TTS → VB-Cable).",
                        f"Active ({microfono_nombre} + TTS → VB-Cable).",
                    ),
                )
            )
    else:
        items.append(
            ItemDiagnostico(
                id="microfono",
                titulo=tx("Puente de micrófono", "Microphone bridge"),
                estado="neutro",
                mensaje=tx("Desactivado (solo texto)", "Disabled (text only)"),
            )
        )

    items.append(
        ItemDiagnostico(
            id="discord",
            titulo=tx("Recordatorio Discord", "Discord reminder"),
            estado="info",
            mensaje=tx(
                "En Discord, elige 'CABLE Output' como micrófono.",
                "In Discord, choose 'CABLE Output' as your microphone.",
            ),
        )
    )

    info_qwen = qwen_info or {}
    qwen_ok = bool(info_qwen.get("disponible", False))
    qwen_ruta = str(info_qwen.get("ruta_instalacion", ".venv-qwen"))
    qwen_voces = list(info_qwen.get("voces", [])) if isinstance(info_qwen.get("voces"), list) else []
    gpu_info = info_qwen.get("gpu") if isinstance(info_qwen.get("gpu"), dict) else {}
    gpu_msg = (
        formatear_mensaje_gpu(gpu_info, idioma=idioma)
        if gpu_info and ("disponible" in gpu_info or "recomendacion" in gpu_info)
        else str(gpu_info.get("mensaje", "")).strip()
    )
    sufijo_gpu = f" · GPU: {gpu_msg}" if gpu_msg else ""

    if qwen_ok and qwen_voces:
        items.append(
            ItemDiagnostico(
                id="qwen",
                titulo=tx("Voces clonadas (Qwen3-TTS)", "Cloned voices (Qwen3-TTS)"),
                estado="verde",
                mensaje=tx(
                    f"{len(qwen_voces)} clip(s) listos. Carpeta Qwen3: {qwen_ruta}{sufijo_gpu}",
                    f"{len(qwen_voces)} clip(s) ready. Qwen3 folder: {qwen_ruta}{sufijo_gpu}",
                ),
                accion="desinstalar_qwen",
            )
        )
    elif qwen_ok:
        items.append(
            ItemDiagnostico(
                id="qwen",
                titulo=tx("Voces clonadas (Qwen3-TTS)", "Cloned voices (Qwen3-TTS)"),
                estado="info",
                mensaje=tx(
                    f"Qwen3 instalado en {qwen_ruta}; agrega un clip .wav/.mp3 en voces/.{sufijo_gpu}",
                    f"Qwen3 installed at {qwen_ruta}; add a .wav/.mp3 clip in voces/.{sufijo_gpu}",
                ),
                accion="desinstalar_qwen",
            )
        )
    else:
        items.append(
            ItemDiagnostico(
                id="qwen",
                titulo=tx("Voces clonadas (Qwen3-TTS)", "Cloned voices (Qwen3-TTS)"),
                estado="amarillo",
                mensaje=tx(
                    f"Qwen3-TTS no instalado (opcional). Se instalará en: {qwen_ruta}{sufijo_gpu}",
                    f"Qwen3-TTS not installed (optional). Will install at: {qwen_ruta}{sufijo_gpu}",
                ),
                accion="descargar_qwen_bat",
                url="/api/qwen/descargar-instalador",
            )
        )

    info_dictado = dictado_info or {}
    dictado_ok = bool(info_dictado.get("disponible", False))
    dictado_ruta = str(info_dictado.get("ruta_instalacion", ".venv-whisper"))
    dictado_modelo = str(info_dictado.get("modelo", "small"))
    if dictado_ok:
        items.append(
            ItemDiagnostico(
                id="dictado",
                titulo=tx("Dictado por voz (Whisper)", "Voice dictation (Whisper)"),
                estado="verde",
                mensaje=tx(
                    f"Listo (modelo {dictado_modelo} · CPU int8). Carpeta: {dictado_ruta}",
                    f"Ready ({dictado_modelo} model · CPU int8). Folder: {dictado_ruta}",
                ),
                accion="desinstalar_dictado",
            )
        )
    else:
        items.append(
            ItemDiagnostico(
                id="dictado",
                titulo=tx("Dictado por voz (Whisper)", "Voice dictation (Whisper)"),
                estado="amarillo",
                mensaje=tx(
                    f"No instalado (opcional, ~300 MB en CPU). Se instalará en: {dictado_ruta}",
                    f"Not installed (optional, ~300 MB on CPU). Will install at: {dictado_ruta}",
                ),
                accion="instalar_dictado",
            )
        )

    tiene_criticos = any(item.estado == "rojo" for item in items)
    return {
        "ok": not tiene_criticos,
        "tiene_criticos": tiene_criticos,
        "cable_indice": cable.indice if cable is not None else None,
        "items": [asdict(item) for item in items],
    }
