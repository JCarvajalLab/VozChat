"""Panel de estado (diagnóstico) para VozChat."""

from __future__ import annotations

from dataclasses import asdict, dataclass

from vozchat.audio.dispositivos import (
    DispositivoAudio,
    buscar_vb_cable,
    listar_dispositivos_salida,
)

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
) -> dict[str, object]:
    """Evalúa el estado de VB-Cable, salida, motor de voz y monitoreo."""
    lista = listar_dispositivos_salida() if dispositivos is None else dispositivos
    cable = buscar_vb_cable(lista)
    por_id = {dev.indice: dev for dev in lista}

    items: list[ItemDiagnostico] = []

    if cable is not None:
        items.append(
            ItemDiagnostico(
                id="vb_cable",
                titulo="VB-Cable instalado",
                estado="verde",
                mensaje=f"Detectado: {cable.nombre}",
            )
        )
    else:
        items.append(
            ItemDiagnostico(
                id="vb_cable",
                titulo="VB-Cable instalado",
                estado="rojo",
                mensaje="No tienes VB-Cable instalado. Instálalo y reinicia Windows.",
                accion="descargar_vbcable",
                url=URL_DESCARGA_VBCABLE,
            )
        )

    seleccionado = por_id.get(dispositivo_salida_id) if dispositivo_salida_id is not None else None
    if seleccionado is not None and seleccionado.es_vb_cable:
        items.append(
            ItemDiagnostico(
                id="salida",
                titulo="Salida configurada",
                estado="verde",
                mensaje=f"Saliendo por {seleccionado.nombre}",
            )
        )
    elif seleccionado is not None and cable is not None:
        items.append(
            ItemDiagnostico(
                id="salida",
                titulo="Salida configurada",
                estado="amarillo",
                mensaje=f"La voz está saliendo por '{seleccionado.nombre}'.",
                accion="usar_cable_input",
            )
        )
    elif cable is not None:
        items.append(
            ItemDiagnostico(
                id="salida",
                titulo="Salida configurada",
                estado="amarillo",
                mensaje="No hay salida seleccionada. Selecciona CABLE Input.",
                accion="usar_cable_input",
            )
        )
    else:
        items.append(
            ItemDiagnostico(
                id="salida",
                titulo="Salida configurada",
                estado="rojo",
                mensaje="Sin dispositivo CABLE Input disponible.",
            )
        )

    if edge_tts_ok:
        extra = " (respaldo offline Piper listo)" if piper_ok else ""
        items.append(
            ItemDiagnostico(
                id="motor_tts",
                titulo="Motor de voz",
                estado="verde",
                mensaje=f"Edge TTS responde correctamente{extra}.",
            )
        )
    elif piper_ok:
        items.append(
            ItemDiagnostico(
                id="motor_tts",
                titulo="Motor de voz",
                estado="amarillo",
                mensaje="Sin internet: usando voz offline (Piper).",
            )
        )
    else:
        items.append(
            ItemDiagnostico(
                id="motor_tts",
                titulo="Motor de voz",
                estado="rojo",
                mensaje="Edge TTS no responde y no hay modelo Piper (.onnx) en voces/.",
            )
        )

    monitor = por_id.get(dispositivo_monitor_id) if dispositivo_monitor_id is not None else None
    if monitor is not None:
        items.append(
            ItemDiagnostico(
                id="escucharme",
                titulo="Escucharme (opcional)",
                estado="verde",
                mensaje=f"Audífonos: {monitor.nombre}",
            )
        )
    else:
        items.append(
            ItemDiagnostico(
                id="escucharme",
                titulo="Escucharme (opcional)",
                estado="neutro",
                mensaje="Desactivado",
            )
        )

    if microfono_nombre:
        if microfono_silenciado:
            items.append(
                ItemDiagnostico(
                    id="microfono",
                    titulo="Puente de micrófono",
                    estado="info",
                    mensaje=f"Silenciado ({microfono_nombre}); solo sale TTS por VB-Cable.",
                )
            )
        else:
            items.append(
                ItemDiagnostico(
                    id="microfono",
                    titulo="Puente de micrófono",
                    estado="verde",
                    mensaje=f"Activo ({microfono_nombre} + TTS → VB-Cable).",
                )
            )
    else:
        items.append(
            ItemDiagnostico(
                id="microfono",
                titulo="Puente de micrófono",
                estado="neutro",
                mensaje="Desactivado (solo texto)",
            )
        )

    items.append(
        ItemDiagnostico(
            id="discord",
            titulo="Recordatorio Discord",
            estado="info",
            mensaje="En Discord, elige 'CABLE Output' como micrófono.",
        )
    )

    info_qwen = qwen_info or {}
    qwen_ok = bool(info_qwen.get("disponible", False))
    qwen_ruta = str(info_qwen.get("ruta_instalacion", ".venv-qwen"))
    qwen_voces = list(info_qwen.get("voces", [])) if isinstance(info_qwen.get("voces"), list) else []
    gpu_info = info_qwen.get("gpu") if isinstance(info_qwen.get("gpu"), dict) else {}
    gpu_msg = str(gpu_info.get("mensaje", "")).strip()
    sufijo_gpu = f" · GPU: {gpu_msg}" if gpu_msg else ""

    if qwen_ok and qwen_voces:
        items.append(
            ItemDiagnostico(
                id="qwen",
                titulo="Voces clonadas (Qwen3-TTS)",
                estado="verde",
                mensaje=f"{len(qwen_voces)} clip(s) listos. Carpeta Qwen3: {qwen_ruta}{sufijo_gpu}",
                accion="desinstalar_qwen",
            )
        )
    elif qwen_ok:
        items.append(
            ItemDiagnostico(
                id="qwen",
                titulo="Voces clonadas (Qwen3-TTS)",
                estado="info",
                mensaje=f"Qwen3 instalado en {qwen_ruta}; agrega un clip .wav/.mp3 en voces/.{sufijo_gpu}",
                accion="desinstalar_qwen",
            )
        )
    else:
        items.append(
            ItemDiagnostico(
                id="qwen",
                titulo="Voces clonadas (Qwen3-TTS)",
                estado="amarillo",
                mensaje=(
                    "Qwen3-TTS no instalado (opcional). Instala aquí o descarga instalar_qwen.bat "
                    f"junto a VozChat; se guardará en: {qwen_ruta}{sufijo_gpu}"
                ),
                accion="descargar_qwen_bat",
                url="/api/qwen/descargar-instalador",
            )
        )

    tiene_criticos = any(item.estado == "rojo" for item in items)
    return {
        "ok": not tiene_criticos,
        "tiene_criticos": tiene_criticos,
        "cable_indice": cable.indice if cable is not None else None,
        "items": [asdict(item) for item in items],
    }
