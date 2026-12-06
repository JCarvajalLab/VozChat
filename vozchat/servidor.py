"""Servidor local FastAPI (127.0.0.1) con autenticación por token de sesión."""

from __future__ import annotations

import io
import os
import re
import secrets
import shutil
import subprocess
import sys
import threading
import urllib.request
import webbrowser
import zipfile
from collections import deque
from collections.abc import Callable
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Annotated

from anyio import to_thread
from fastapi import Depends, FastAPI, Header, HTTPException, Request, status
from fastapi.responses import HTMLResponse, Response
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from vozchat.audio.dispositivos import (
    buscar_vb_cable,
    listar_dispositivos_entrada,
    listar_dispositivos_salida,
    refrescar_dispositivos_audio,
)
from vozchat.audio.mezclador import MezcladorMicrofono
from vozchat.audio.reproductor import (
    ErrorReproduccion,
    calcular_nivel_audio,
)
from vozchat.cache import CacheAudio
from vozchat.cola import ColaMensajes, ElementoCola
from vozchat.config import Configuracion, LimitadorTasa, validar_texto
from vozchat.diagnostico import URL_DESCARGA_VBCABLE, ejecutar_diagnostico
from vozchat.frases import cargar_frases_rapidas, guardar_frases_rapidas
from vozchat.ortografia import sugerir_correcciones
from vozchat.rutas import (
    carpeta_cache,
    carpeta_rvc,
    carpeta_voces,
    carpeta_web,
    directorio_datos,
    directorio_recursos,
)
from vozchat.tts.edge import (
    AudioGenerado,
    ErrorTTS,
    decodificar_mp3,
    listar_voces_espanol_async,
    sintetizar_mp3_async,
    verificar_edge_tts_async,
)
from vozchat.tts.piper import piper_disponible, sintetizar_piper_pcm
from vozchat.tts.rvc import (
    buscar_modelos_rvc,
    convertir_con_rvc,
    detener_worker_rvc,
    estado_rvc,
    parametros_recomendados_rvc,
)
from vozchat.tts.xtts import estado_xtts, sintetizar_xtts

WEB_DIR = carpeta_web()
RAIZ_DIR = directorio_datos()
FRASE_PRUEBA = "Hola, esto es VozChat"
_EXTENSIONES_VOZ = {".pth", ".index", ".onnx", ".json"}
_MAX_BYTES_VOZ = 500 * 1024 * 1024
_NOMBRE_ARCHIVO_RE = re.compile(r"[^A-Za-z0-9._-]")
_SUBPROCESS_FLAGS = getattr(subprocess, "CREATE_NO_WINDOW", 0) if sys.platform == "win32" else 0


def _cache_habilitada_env() -> bool:
    return os.getenv("VOZCHAT_CACHE_ENABLED", "true").strip().lower() not in ("0", "false", "no")


@dataclass
class EstadoServidor:
    """Estado en memoria de la sesión activa de VozChat."""

    config: Configuracion = field(default_factory=Configuracion.desde_entorno)
    token: str = field(default_factory=lambda: secrets.token_urlsafe(32))
    voz: str = "es-MX-JorgeNeural"
    velocidad: float = 1.0
    volumen: float = 1.0
    salida_id: int | None = None
    monitor_id: int | None = None
    microfono_id: int | None = None
    microfono_silenciado: bool = False
    modelo_rvc: str | None = None
    voz_xtts: str | None = None
    pitch_rvc: int = 0
    rvc_index_rate: float = 0.75
    rvc_protect: float = 0.33
    rvc_modo: str = "rmvpe"
    rvc_manual: bool = False
    siempre_visible: bool = False
    atajo_activo: bool = False
    cache_dir: Path | None = field(default_factory=carpeta_cache)
    frases_path: Path = field(default_factory=lambda: carpeta_cache() / "frases_rapidas.json")
    voces_dir: Path = field(default_factory=carpeta_voces)
    rvc_dir: Path = field(default_factory=carpeta_rvc)
    on_top_callback: Callable[[bool], None] | None = None
    elegir_ruta_rvc_callback: Callable[[], str | None] | None = None
    elegir_carpeta_voz_callback: Callable[[], str | None] | None = None
    elegir_archivos_voz_callback: Callable[[], list[str]] | None = None
    rvc_progreso: dict[str, object] = field(
        default_factory=lambda: {
            "activo": False,
            "porcentaje": 0,
            "mensaje": "",
            "error": None,
        }
    )
    historial: deque[dict[str, str]] = field(default_factory=lambda: deque(maxlen=30))
    voces_cache: list[dict[str, str]] | None = None
    frases_rapidas: list[str] = field(init=False)
    limitador: LimitadorTasa = field(init=False)
    cache: CacheAudio = field(init=False)
    mezclador: MezcladorMicrofono = field(init=False)
    cola: ColaMensajes = field(init=False)

    def __post_init__(self) -> None:
        self.voz = self.config.default_voice
        self.voces_dir.mkdir(parents=True, exist_ok=True)
        self.limitador = LimitadorTasa(max_por_segundo=self.config.rate_limit_per_sec)
        self.cache = CacheAudio(
            habilitada=_cache_habilitada_env(),
            directorio=self.cache_dir,
        )
        self.frases_rapidas = cargar_frases_rapidas(self.frases_path)
        self.mezclador = MezcladorMicrofono()
        self.cola = ColaMensajes(
            al_error=lambda exc: print(f"[VozChat audio] {exc}", flush=True),
            mezclador=self.mezclador,
        )
        if self.salida_id is None:
            try:
                cable = buscar_vb_cable(palabra_cable=self.config.cable_keyword)
                if cable is not None:
                    self.salida_id = cable.indice
            except Exception:  # noqa: BLE001
                self.salida_id = None


class SolicitudHablar(BaseModel):
    texto: str = Field(..., min_length=1, max_length=1000)
    voz: str | None = None
    velocidad: float | None = Field(default=None, ge=0.5, le=2.0)
    volumen: float | None = Field(default=None, ge=0.0, le=2.0)


class SolicitudConfig(BaseModel):
    voz: str | None = None
    velocidad: float | None = Field(default=None, ge=0.5, le=2.0)
    volumen: float | None = Field(default=None, ge=0.0, le=2.0)
    salida_id: int | None = None
    monitor_id: int | None = None
    desactivar_monitor: bool = False
    microfono_id: int | None = None
    desactivar_microfono: bool = False
    microfono_silenciado: bool | None = None
    usar_cable_input: bool = False
    siempre_visible: bool | None = None
    modelo_rvc: str | None = None
    desactivar_rvc: bool = False
    voz_xtts: str | None = None
    desactivar_xtts: bool = False
    pitch_rvc: int | None = Field(default=None, ge=-12, le=12)
    rvc_index_rate: float | None = Field(default=None, ge=0.0, le=1.0)
    rvc_protect: float | None = Field(default=None, ge=0.0, le=0.5)
    rvc_modo: str | None = None
    rvc_manual: bool | None = None


class SolicitudFrases(BaseModel):
    frases: list[str] = Field(..., max_length=20)


class SolicitudOrtografia(BaseModel):
    texto: str = Field(default="", max_length=2000)


def crear_app(estado: EstadoServidor | None = None) -> FastAPI:
    """Construye la aplicación FastAPI local para VozChat."""
    estado_actual = estado or EstadoServidor()
    app = FastAPI(title="VozChat Local", docs_url=None, redoc_url=None, openapi_url=None)
    app.state.vozchat = estado_actual

    if WEB_DIR.exists():
        app.mount("/static", StaticFiles(directory=str(WEB_DIR)), name="static")

    def _aplicar_recomendados_rvc(nombre_modelo: str | None) -> None:
        if not nombre_modelo:
            return
        modelos = buscar_modelos_rvc(estado_actual.voces_dir)
        modelo = next((m for m in modelos if m.nombre == nombre_modelo), None)
        if modelo is None:
            return
        rec = parametros_recomendados_rvc(modelo)
        estado_actual.rvc_index_rate = float(rec["rvc_index_rate"])
        estado_actual.rvc_protect = float(rec["rvc_protect"])
        estado_actual.rvc_modo = str(rec["rvc_modo"])

    def verificar_token(
        x_vozchat_token: Annotated[str | None, Header(alias="X-VozChat-Token")] = None,
    ) -> None:
        if not x_vozchat_token or not secrets.compare_digest(
            x_vozchat_token, estado_actual.token
        ):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Token de sesión inválido o ausente.",
            )

    @app.get("/", response_class=HTMLResponse)
    async def inicio() -> HTMLResponse:
        index_path = WEB_DIR / "index.html"
        if not index_path.exists():
            return HTMLResponse("<h1>VozChat</h1><p>Interfaz web no encontrada.</p>")
        html = index_path.read_text(encoding="utf-8")
        html = html.replace("__VOZCHAT_TOKEN__", estado_actual.token)
        return HTMLResponse(html)

    @app.get("/api/estado", dependencies=[Depends(verificar_token)])
    async def obtener_estado(revisar_tts: bool = False) -> dict[str, object]:
        if (
            revisar_tts
            and not estado_actual.cola.esta_reproduciendo()
            and not estado_actual.mezclador.esta_activo()
        ):
            refrescar_dispositivos_audio()
        try:
            dispositivos = listar_dispositivos_salida(
                estado_actual.config.cable_keyword, solo_principales=True
            )
        except Exception:  # noqa: BLE001
            dispositivos = []

        try:
            microfonos = listar_dispositivos_entrada(solo_principales=True)
        except Exception:  # noqa: BLE001
            microfonos = []

        cable_detectado = next((d for d in dispositivos if d.es_vb_cable), None)
        if estado_actual.salida_id is None and cable_detectado is not None:
            estado_actual.salida_id = cable_detectado.indice
        elif estado_actual.salida_id is not None and not any(
            d.indice == estado_actual.salida_id for d in dispositivos
        ):
            estado_actual.salida_id = (
                cable_detectado.indice if cable_detectado is not None else None
            )

        micro_activo = next(
            (m for m in microfonos if m.indice == estado_actual.microfono_id), None
        )
        if estado_actual.microfono_id is not None and (
            micro_activo is None or estado_actual.salida_id is None
        ):
            estado_actual.mezclador.detener()
            estado_actual.microfono_id = None
            micro_activo = None

        if revisar_tts or estado_actual.voces_cache is None:
            tts_ok = await verificar_edge_tts_async()
        else:
            tts_ok = True

        piper_ok = piper_disponible([estado_actual.voces_dir, RAIZ_DIR / "modelos_piper"])
        rvc_info = estado_rvc(estado_actual.voces_dir)
        xtts_info = estado_xtts(estado_actual.voces_dir)
        diagnostico = ejecutar_diagnostico(
            dispositivo_salida_id=estado_actual.salida_id,
            dispositivo_monitor_id=estado_actual.monitor_id,
            edge_tts_ok=tts_ok,
            dispositivos=dispositivos,
            piper_ok=piper_ok,
            rvc_info=rvc_info,
            microfono_nombre=micro_activo.nombre if micro_activo else None,
            microfono_silenciado=estado_actual.microfono_silenciado,
        )

        return {
            "config": {
                "voz": estado_actual.voz,
                "velocidad": estado_actual.velocidad,
                "volumen": estado_actual.volumen,
                "salida_id": estado_actual.salida_id,
                "monitor_id": estado_actual.monitor_id,
                "microfono_id": estado_actual.microfono_id,
                "microfono_silenciado": estado_actual.microfono_silenciado,
                "mezclador_activo": estado_actual.mezclador.esta_activo(),
                "modelo_rvc": estado_actual.modelo_rvc,
                "voz_xtts": estado_actual.voz_xtts,
                "pitch_rvc": estado_actual.pitch_rvc,
                "rvc_index_rate": estado_actual.rvc_index_rate,
                "rvc_protect": estado_actual.rvc_protect,
                "rvc_modo": estado_actual.rvc_modo,
                "rvc_manual": estado_actual.rvc_manual,
                "siempre_visible": estado_actual.siempre_visible,
                "atajo_activo": estado_actual.atajo_activo,
                "max_text_length": estado_actual.config.max_text_length,
            },
            "rvc": rvc_info,
            "xtts": xtts_info,
            "cola": {
                "pendientes": estado_actual.cola.pendientes(),
                "reproduciendo": estado_actual.cola.esta_reproduciendo(),
            },
            "frases_rapidas": list(estado_actual.frases_rapidas),
            "dispositivos": [
                {
                    "indice": d.indice,
                    "nombre": d.nombre,
                    "canales_salida": d.canales_salida,
                    "es_vb_cable": d.es_vb_cable,
                    "es_virtual": d.es_virtual,
                    "es_predeterminado": d.es_predeterminado,
                }
                for d in dispositivos
            ],
            "microfonos": [
                {
                    "indice": m.indice,
                    "nombre": m.nombre,
                    "canales_entrada": m.canales_entrada,
                    "es_vb_cable": m.es_vb_cable,
                    "es_virtual": m.es_virtual,
                    "es_predeterminado": m.es_predeterminado,
                }
                for m in microfonos
            ],
            "diagnostico": diagnostico,
            "historial": list(estado_actual.historial),
        }

    @app.get("/api/microfono/nivel", dependencies=[Depends(verificar_token)])
    async def obtener_nivel_microfono() -> dict[str, object]:
        return {
            "activo": estado_actual.mezclador.esta_activo(),
            "silenciado": estado_actual.microfono_silenciado,
            "nivel": estado_actual.mezclador.nivel_microfono(),
        }

    @app.get("/api/voces", dependencies=[Depends(verificar_token)])
    async def obtener_voces() -> dict[str, object]:
        if estado_actual.voces_cache is None:
            try:
                estado_actual.voces_cache = await listar_voces_espanol_async()
            except Exception as exc:  # noqa: BLE001
                raise HTTPException(
                    status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                    detail=f"No se pudieron obtener las voces: {exc}",
                ) from exc
        return {"voces": estado_actual.voces_cache}

    async def _sintetizar_con_respaldo(
        texto_limpio: str,
        voz: str,
        velocidad: float,
    ) -> tuple[AudioGenerado, str, bool]:
        voz_xtts = estado_actual.voz_xtts
        if voz_xtts:
            clave_xtts = estado_actual.cache.construir_clave(
                f"xtts:{voz_xtts}", "es", velocidad, texto_limpio
            )
            xtts_cache = estado_actual.cache.obtener(clave_xtts)
            if xtts_cache is not None:
                return xtts_cache, "xtts", True
            try:
                audio_xtts = await to_thread.run_sync(
                    sintetizar_xtts,
                    texto_limpio,
                    voz_xtts,
                    estado_actual.voces_dir,
                    "es",
                )
            except ErrorTTS as exc_xtts:
                raise HTTPException(
                    status_code=status.HTTP_502_BAD_GATEWAY,
                    detail=str(exc_xtts),
                ) from exc_xtts
            estado_actual.cache.guardar(clave_xtts, audio_xtts)
            return audio_xtts, "xtts", False

        modelo_rvc = estado_actual.modelo_rvc
        pitch_rvc = estado_actual.pitch_rvc
        rvc_index_rate = estado_actual.rvc_index_rate
        rvc_protect = estado_actual.rvc_protect
        rvc_modo = estado_actual.rvc_modo

        if modelo_rvc:
            clave_rvc = estado_actual.cache.construir_clave(
                (
                    f"rvc:{modelo_rvc}:{pitch_rvc}"
                    f":{rvc_index_rate:.2f}:{rvc_protect:.2f}:{rvc_modo}"
                ),
                voz,
                velocidad,
                texto_limpio,
            )
            rvc_cache = estado_actual.cache.obtener(clave_rvc)
            if rvc_cache is not None:
                return rvc_cache, "rvc", True

        clave_edge = estado_actual.cache.construir_clave("edge", voz, velocidad, texto_limpio)
        audio_base = estado_actual.cache.obtener(clave_edge)
        motor = "edge"
        desde_cache = audio_base is not None

        if audio_base is None:
            try:
                mp3_bytes = await sintetizar_mp3_async(texto_limpio, voz=voz, velocidad=velocidad)
                audio_base = decodificar_mp3(mp3_bytes)
                estado_actual.cache.guardar(clave_edge, audio_base)
            except (ValueError, ErrorTTS) as exc_edge:
                if piper_disponible([estado_actual.voces_dir, RAIZ_DIR / "modelos_piper"]):
                    clave_piper = estado_actual.cache.construir_clave(
                        "piper", "local", velocidad, texto_limpio
                    )
                    audio_base = estado_actual.cache.obtener(clave_piper)
                    desde_cache = audio_base is not None
                    if audio_base is None:
                        audio_base = sintetizar_piper_pcm(
                            texto_limpio,
                            velocidad=velocidad,
                            directorios=[estado_actual.voces_dir, RAIZ_DIR / "modelos_piper"],
                        )
                        estado_actual.cache.guardar(clave_piper, audio_base)
                    motor = "piper"
                else:
                    raise HTTPException(
                        status_code=status.HTTP_502_BAD_GATEWAY,
                        detail=str(exc_edge),
                    ) from exc_edge

        if modelo_rvc:
            try:
                audio_rvc = await to_thread.run_sync(
                    convertir_con_rvc,
                    audio_base,
                    modelo_rvc,
                    pitch_rvc,
                    estado_actual.voces_dir,
                    rvc_index_rate,
                    rvc_protect,
                    rvc_modo,
                )
            except ErrorTTS as exc_rvc:
                raise HTTPException(
                    status_code=status.HTTP_502_BAD_GATEWAY,
                    detail=str(exc_rvc),
                ) from exc_rvc
            assert clave_rvc is not None
            estado_actual.cache.guardar(clave_rvc, audio_rvc)
            return audio_rvc, "rvc", False

        return audio_base, motor, desde_cache

    async def _sintetizar_y_reproducir(
        texto_limpio: str,
        voz: str,
        velocidad: float,
        volumen: float,
    ) -> tuple[float, int, str, bool]:
        audio, motor, desde_cache = await _sintetizar_con_respaldo(
            texto_limpio, voz=voz, velocidad=velocidad
        )
        nivel = calcular_nivel_audio(audio.muestras)
        pendientes = estado_actual.cola.encolar(
            ElementoCola(
                audio=audio,
                salida_id=estado_actual.salida_id,
                volumen=volumen,
                monitor_id=estado_actual.monitor_id,
            )
        )
        return nivel, pendientes, motor, desde_cache

    @app.post("/api/hablar", dependencies=[Depends(verificar_token)])
    async def api_hablar(body: SolicitudHablar) -> dict[str, object]:
        try:
            texto_limpio = validar_texto(
                body.texto, max_length=estado_actual.config.max_text_length
            )
        except ValueError as exc:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc

        if not estado_actual.limitador.permitir():
            raise HTTPException(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                detail="Demasiados mensajes seguidos. Espera un segundo.",
            )

        voz = body.voz or estado_actual.voz
        velocidad = body.velocidad if body.velocidad is not None else estado_actual.velocidad
        volumen = body.volumen if body.volumen is not None else estado_actual.volumen

        nivel, pendientes, motor, desde_cache = await _sintetizar_y_reproducir(
            texto_limpio, voz, velocidad, volumen
        )

        if motor == "rvc" and estado_actual.modelo_rvc:
            etiqueta_voz = f"RVC: {estado_actual.modelo_rvc}"
        elif motor == "xtts" and estado_actual.voz_xtts:
            etiqueta_voz = f"XTTS: {estado_actual.voz_xtts}"
        elif motor == "edge":
            etiqueta_voz = voz
        else:
            etiqueta_voz = "Piper (offline)"

        entrada = {
            "id": secrets.token_hex(4),
            "texto": texto_limpio,
            "voz": etiqueta_voz,
            "hora": datetime.now().strftime("%H:%M:%S"),
        }
        clave_texto = texto_limpio.casefold()
        filtrados = [
            item for item in estado_actual.historial if item["texto"].casefold() != clave_texto
        ]
        estado_actual.historial.clear()
        estado_actual.historial.extend(filtrados)
        estado_actual.historial.appendleft(entrada)

        return {
            "ok": True,
            "nivel": nivel,
            "pendientes": pendientes,
            "motor": motor,
            "desde_cache": desde_cache,
            "entrada": entrada,
            "historial": list(estado_actual.historial),
        }

    @app.post("/api/probar", dependencies=[Depends(verificar_token)])
    async def api_probar() -> dict[str, object]:
        nivel, pendientes, motor, _ = await _sintetizar_y_reproducir(
            FRASE_PRUEBA,
            estado_actual.voz,
            estado_actual.velocidad,
            estado_actual.volumen,
        )
        return {
            "ok": True,
            "nivel": nivel,
            "pendientes": pendientes,
            "motor": motor,
            "texto": FRASE_PRUEBA,
        }

    @app.post("/api/detener", dependencies=[Depends(verificar_token)])
    async def api_detener() -> dict[str, bool]:
        estado_actual.cola.limpiar_y_detener()
        return {"ok": True}

    @app.post("/api/config", dependencies=[Depends(verificar_token)])
    async def api_config(body: SolicitudConfig) -> dict[str, object]:
        if body.voz is not None:
            estado_actual.voz = body.voz
        if body.velocidad is not None:
            estado_actual.velocidad = body.velocidad
        if body.volumen is not None:
            estado_actual.volumen = body.volumen
        if body.usar_cable_input:
            cable = buscar_vb_cable(palabra_cable=estado_actual.config.cable_keyword)
            if cable is None:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="No se detectó CABLE Input (VB-Cable).",
                )
            estado_actual.salida_id = cable.indice
        elif body.salida_id is not None:
            estado_actual.salida_id = body.salida_id

        if body.desactivar_monitor:
            estado_actual.monitor_id = None
        elif body.monitor_id is not None:
            estado_actual.monitor_id = body.monitor_id

        if body.desactivar_microfono:
            estado_actual.mezclador.detener()
            estado_actual.microfono_id = None
        elif body.microfono_id is not None:
            if estado_actual.salida_id is None:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Instala o selecciona VB-Cable (CABLE Input) antes de activar el micrófono.",
                )
            try:
                estado_actual.mezclador.iniciar(body.microfono_id, estado_actual.salida_id)
            except ErrorReproduccion as exc:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)
                ) from exc
            estado_actual.microfono_id = body.microfono_id
        elif (
            (body.usar_cable_input or body.salida_id is not None)
            and estado_actual.microfono_id is not None
            and estado_actual.salida_id is not None
        ):
            try:
                estado_actual.mezclador.iniciar(
                    estado_actual.microfono_id, estado_actual.salida_id
                )
            except ErrorReproduccion:
                estado_actual.mezclador.detener()
                estado_actual.microfono_id = None

        if body.microfono_silenciado is not None:
            estado_actual.microfono_silenciado = estado_actual.mezclador.establecer_silencio(
                body.microfono_silenciado
            )

        if body.siempre_visible is not None:
            estado_actual.siempre_visible = body.siempre_visible
            if estado_actual.on_top_callback is not None:
                try:
                    estado_actual.on_top_callback(body.siempre_visible)
                except Exception:  # noqa: BLE001
                    pass

        if body.rvc_manual is not None:
            estado_actual.rvc_manual = body.rvc_manual

        if body.desactivar_rvc:
            estado_actual.modelo_rvc = None
        elif body.modelo_rvc is not None:
            estado_actual.modelo_rvc = body.modelo_rvc.strip() or None
            if estado_actual.modelo_rvc:
                estado_actual.voz_xtts = None
            if estado_actual.modelo_rvc and not estado_actual.rvc_manual:
                _aplicar_recomendados_rvc(estado_actual.modelo_rvc)

        if body.desactivar_xtts:
            estado_actual.voz_xtts = None
        elif body.voz_xtts is not None:
            estado_actual.voz_xtts = body.voz_xtts.strip() or None
            if estado_actual.voz_xtts:
                estado_actual.modelo_rvc = None

        if body.rvc_manual is False and estado_actual.modelo_rvc:
            _aplicar_recomendados_rvc(estado_actual.modelo_rvc)

        if body.pitch_rvc is not None:
            estado_actual.pitch_rvc = body.pitch_rvc
        if body.rvc_index_rate is not None:
            estado_actual.rvc_index_rate = body.rvc_index_rate
        if body.rvc_protect is not None:
            estado_actual.rvc_protect = body.rvc_protect
        if body.rvc_modo is not None:
            if body.rvc_modo not in {"rmvpe", "harvest", "pm"}:
                raise HTTPException(
                    status_code=400,
                    detail="Modo RVC inválido (usa 'rmvpe', 'harvest' o 'pm').",
                )
            estado_actual.rvc_modo = body.rvc_modo

        return {
            "ok": True,
            "config": {
                "voz": estado_actual.voz,
                "velocidad": estado_actual.velocidad,
                "volumen": estado_actual.volumen,
                "salida_id": estado_actual.salida_id,
                "monitor_id": estado_actual.monitor_id,
                "microfono_id": estado_actual.microfono_id,
                "microfono_silenciado": estado_actual.microfono_silenciado,
                "mezclador_activo": estado_actual.mezclador.esta_activo(),
                "modelo_rvc": estado_actual.modelo_rvc,
                "voz_xtts": estado_actual.voz_xtts,
                "pitch_rvc": estado_actual.pitch_rvc,
                "rvc_index_rate": estado_actual.rvc_index_rate,
                "rvc_protect": estado_actual.rvc_protect,
                "rvc_modo": estado_actual.rvc_modo,
                "rvc_manual": estado_actual.rvc_manual,
                "siempre_visible": estado_actual.siempre_visible,
            },
        }

    @app.get("/api/frases", dependencies=[Depends(verificar_token)])
    async def api_obtener_frases() -> dict[str, list[str]]:
        return {"frases": list(estado_actual.frases_rapidas)}

    @app.put("/api/frases", dependencies=[Depends(verificar_token)])
    async def api_guardar_frases(body: SolicitudFrases) -> dict[str, object]:
        estado_actual.frases_rapidas = guardar_frases_rapidas(
            estado_actual.frases_path, body.frases
        )
        return {"ok": True, "frases": list(estado_actual.frases_rapidas)}

    @app.post("/api/ortografia", dependencies=[Depends(verificar_token)])
    async def api_ortografia(body: SolicitudOrtografia) -> dict[str, object]:
        recortado = body.texto[: estado_actual.config.max_text_length]
        return {"sugerencias": sugerir_correcciones(recortado)}

    @app.delete("/api/historial", dependencies=[Depends(verificar_token)])
    async def api_limpiar_historial() -> dict[str, bool]:
        estado_actual.historial.clear()
        return {"ok": True}

    @app.post("/api/voces/importar", dependencies=[Depends(verificar_token)])
    async def api_importar_voz(
        request: Request,
        x_archivo_nombre: Annotated[str | None, Header(alias="X-Archivo-Nombre")] = None,
    ) -> dict[str, object]:
        if not x_archivo_nombre:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Falta el nombre del archivo.",
            )
        base = Path(x_archivo_nombre).name
        nombre_limpio = _NOMBRE_ARCHIVO_RE.sub("_", base).strip(".")
        if not nombre_limpio:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Nombre de archivo inválido.",
            )
        ext = Path(nombre_limpio).suffix.lower()
        if ext not in _EXTENSIONES_VOZ:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Formato no permitido. Usa archivos .pth, .index, .onnx o .json.",
            )

        estado_actual.voces_dir.mkdir(parents=True, exist_ok=True)
        destino = (estado_actual.voces_dir / nombre_limpio).resolve()
        if destino.parent != estado_actual.voces_dir.resolve():
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Ruta de destino inválida.",
            )

        total = 0
        try:
            with destino.open("wb") as salida:
                async for trozo in request.stream():
                    if not trozo:
                        continue
                    total += len(trozo)
                    if total > _MAX_BYTES_VOZ:
                        raise HTTPException(
                            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
                            detail="El archivo supera el límite de 500 MB.",
                        )
                    salida.write(trozo)
        except HTTPException:
            destino.unlink(missing_ok=True)
            raise

        if total == 0:
            destino.unlink(missing_ok=True)
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="El archivo está vacío.",
            )

        return {
            "ok": True,
            "archivo": nombre_limpio,
            "bytes": total,
            "rvc": estado_rvc(estado_actual.voces_dir),
        }

    @app.post("/api/voces/abrir-carpeta", dependencies=[Depends(verificar_token)])
    async def api_abrir_carpeta_voces() -> dict[str, object]:
        estado_actual.voces_dir.mkdir(parents=True, exist_ok=True)
        if hasattr(os, "startfile"):
            os.startfile(str(estado_actual.voces_dir))  # type: ignore[attr-defined]
        return {"ok": True, "ruta": str(estado_actual.voces_dir)}

    @app.post("/api/voces/importar-carpeta", dependencies=[Depends(verificar_token)])
    async def api_importar_carpeta_voz() -> dict[str, object]:
        if estado_actual.elegir_carpeta_voz_callback is None:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="El selector de carpetas solo está disponible en la ventana de escritorio.",
            )
        ruta_str = await to_thread.run_sync(estado_actual.elegir_carpeta_voz_callback)
        if not ruta_str:
            return {"ok": False, "cancelado": True}

        origen = Path(ruta_str)
        if not origen.exists() or not origen.is_dir():
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="La carpeta seleccionada no es válida.",
            )

        nombre_carpeta = _NOMBRE_ARCHIVO_RE.sub("_", origen.name).strip(".") or "voz"
        destino_dir = (estado_actual.voces_dir / nombre_carpeta).resolve()
        if destino_dir.parent != estado_actual.voces_dir.resolve():
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Nombre de carpeta inválido.",
            )

        archivos_validos = [
            p
            for p in origen.iterdir()
            if p.is_file() and p.suffix.lower() in _EXTENSIONES_VOZ and p.stat().st_size > 0
        ]
        if not archivos_validos:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="La carpeta no contiene archivos .pth, .index, .onnx o .json.",
            )

        destino_dir.mkdir(parents=True, exist_ok=True)
        copiados: list[str] = []
        for archivo in archivos_validos:
            nombre_limpio = _NOMBRE_ARCHIVO_RE.sub("_", archivo.name).strip(".")
            if nombre_limpio:
                shutil.copy2(archivo, destino_dir / nombre_limpio)
                copiados.append(nombre_limpio)

        return {
            "ok": True,
            "carpeta": nombre_carpeta,
            "archivos": copiados,
            "rvc": estado_rvc(estado_actual.voces_dir),
        }

    @app.post("/api/voces/importar-archivos", dependencies=[Depends(verificar_token)])
    async def api_importar_archivos_voz() -> dict[str, object]:
        if estado_actual.elegir_archivos_voz_callback is None:
            return {"ok": True, "usar_subida_web": True}

        rutas = await to_thread.run_sync(estado_actual.elegir_archivos_voz_callback)
        if not rutas:
            return {"ok": False, "cancelado": True}

        estado_actual.voces_dir.mkdir(parents=True, exist_ok=True)
        base_voces = estado_actual.voces_dir.resolve()
        copiados: list[str] = []

        for ruta_str in rutas:
            origen = Path(ruta_str)
            if not origen.is_file():
                continue
            nombre_limpio = _NOMBRE_ARCHIVO_RE.sub("_", origen.name).strip(".")
            if not nombre_limpio or Path(nombre_limpio).suffix.lower() not in _EXTENSIONES_VOZ:
                continue
            if origen.stat().st_size <= 0:
                continue
            destino = (base_voces / nombre_limpio).resolve()
            if destino.parent != base_voces:
                continue
            shutil.copy2(origen, destino)
            copiados.append(nombre_limpio)

        if not copiados:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="No se seleccionaron archivos válidos (.pth, .index, .onnx o .json).",
            )

        return {
            "ok": True,
            "archivos": copiados,
            "rvc": estado_rvc(estado_actual.voces_dir),
        }

    @app.get("/api/rvc/descargar-instalador", dependencies=[Depends(verificar_token)])
    async def api_descargar_instalador_rvc() -> Response:
        bat_path = directorio_recursos() / "instalar_rvc.bat"
        if not bat_path.exists():
            bat_path = RAIZ_DIR / "instalar_rvc.bat"
        if not bat_path.exists():
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="No se encontró instalar_rvc.bat.",
            )
        return Response(
            content=bat_path.read_bytes(),
            media_type="application/octet-stream",
            headers={"Content-Disposition": 'attachment; filename="instalar_rvc.bat"'},
        )

    @app.post("/api/rvc/guardar-instalador", dependencies=[Depends(verificar_token)])
    async def api_guardar_instalador_rvc() -> dict[str, object]:
        bat_path = directorio_recursos() / "instalar_rvc.bat"
        if not bat_path.exists():
            bat_path = RAIZ_DIR / "instalar_rvc.bat"
        if not bat_path.exists():
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="No se encontró instalar_rvc.bat.",
            )

        if estado_actual.elegir_ruta_rvc_callback is None:
            return {"ok": True, "usar_descarga_web": True}

        ruta_str = await to_thread.run_sync(estado_actual.elegir_ruta_rvc_callback)
        if not ruta_str:
            return {"ok": False, "cancelado": True}

        destino = Path(ruta_str)
        if destino.suffix.lower() != ".bat":
            destino = destino.with_suffix(".bat")
        destino.parent.mkdir(parents=True, exist_ok=True)
        destino.write_bytes(bat_path.read_bytes())
        return {"ok": True, "ruta": str(destino)}

    @app.post("/api/rvc/desinstalar", dependencies=[Depends(verificar_token)])
    async def api_desinstalar_rvc() -> dict[str, object]:
        detener_worker_rvc()
        estado_actual.modelo_rvc = None
        if estado_actual.rvc_dir.exists():
            shutil.rmtree(estado_actual.rvc_dir)
        estado_actual.rvc_progreso = {
            "activo": False,
            "porcentaje": 0,
            "mensaje": "",
            "error": None,
        }
        return {"ok": True}

    def _instalar_rvc_worker() -> None:
        rvc_dir = estado_actual.rvc_dir
        python_sys = sys.executable if not getattr(sys, "frozen", False) else shutil.which("python")
        if not python_sys:
            estado_actual.rvc_progreso = {
                "activo": False,
                "porcentaje": 0,
                "mensaje": "",
                "error": "No se encontró Python 3.11 en el sistema para crear .venv-rvc.",
            }
            return

        def _set(pct: int, msg: str) -> None:
            estado_actual.rvc_progreso = {
                "activo": True,
                "porcentaje": pct,
                "mensaje": msg,
                "error": None,
            }

        try:
            _set(10, "Creando entorno aislado .venv-rvc...")
            subprocess.run(
                [python_sys, "-m", "venv", str(rvc_dir)],
                check=True,
                creationflags=_SUBPROCESS_FLAGS,
            )
            py_rvc = str(rvc_dir / "Scripts" / "python.exe")
            pip_rvc = str(rvc_dir / "Scripts" / "pip.exe")

            _set(20, "Preparando pip 24.0 en .venv-rvc...")
            subprocess.run(
                [py_rvc, "-m", "pip", "install", "pip==24.0", "-q"],
                check=True,
                creationflags=_SUBPROCESS_FLAGS,
            )

            _set(35, "Descargando e instalando PyTorch CUDA (~2.5 GB)...")
            subprocess.run(
                [
                    pip_rvc,
                    "install",
                    "torch",
                    "torchaudio",
                    "--index-url",
                    "https://download.pytorch.org/whl/cu124",
                ],
                check=True,
                creationflags=_SUBPROCESS_FLAGS,
            )

            _set(65, "Instalando rvc-python y dependencias de audio...")
            subprocess.run(
                [pip_rvc, "install", "rvc-python", "--no-deps"],
                check=True,
                creationflags=_SUBPROCESS_FLAGS,
            )
            subprocess.run(
                [
                    pip_rvc,
                    "install",
                    "av",
                    "faiss-cpu==1.7.3",
                    "ffmpeg-python",
                    "loguru",
                    "numpy<=1.23.5",
                    "omegaconf>=2.3.0",
                    "hydra-core>=1.3.2",
                    "praat-parselmouth",
                    "pyworld",
                    "soundfile",
                    "torchcrepe",
                    "sacrebleu",
                    "bitarray",
                ],
                check=True,
                creationflags=_SUBPROCESS_FLAGS,
            )

            _set(85, "Descargando y descomprimiendo fairseq...")
            url_fs = "https://github.com/One-sixth/fairseq/archive/main.zip"
            with urllib.request.urlopen(url_fs, timeout=60) as resp:  # noqa: S310
                zip_bytes = resp.read()
            destino_fs = rvc_dir / "Lib" / "site-packages" / "fairseq"
            if destino_fs.exists():
                shutil.rmtree(destino_fs)
            with zipfile.ZipFile(io.BytesIO(zip_bytes)) as zf:
                for miembro in zf.namelist():
                    if miembro.startswith("fairseq-main/fairseq/") and not miembro.endswith("/"):
                        rel = miembro[len("fairseq-main/fairseq/") :]
                        salida = destino_fs / rel
                        salida.parent.mkdir(parents=True, exist_ok=True)
                        salida.write_bytes(zf.read(miembro))

            estado_actual.rvc_progreso = {
                "activo": False,
                "porcentaje": 100,
                "mensaje": "RVC instalado correctamente.",
                "error": None,
            }
        except Exception as exc:  # noqa: BLE001
            estado_actual.rvc_progreso = {
                "activo": False,
                "porcentaje": 0,
                "mensaje": "",
                "error": f"Error al instalar RVC: {exc}",
            }

    @app.post("/api/rvc/instalar", dependencies=[Depends(verificar_token)])
    async def api_instalar_rvc() -> dict[str, object]:
        if estado_actual.rvc_progreso.get("activo"):
            return {"ok": True, "progreso": estado_actual.rvc_progreso}
        estado_actual.rvc_progreso = {
            "activo": True,
            "porcentaje": 5,
            "mensaje": "Iniciando instalación de RVC...",
            "error": None,
        }
        threading.Thread(target=_instalar_rvc_worker, daemon=True).start()
        return {"ok": True, "progreso": estado_actual.rvc_progreso}

    @app.get("/api/rvc/progreso", dependencies=[Depends(verificar_token)])
    async def api_progreso_rvc() -> dict[str, object]:
        return dict(estado_actual.rvc_progreso)

    @app.post("/api/sistema/abrir-vbcable", dependencies=[Depends(verificar_token)])
    async def api_abrir_vbcable() -> dict[str, object]:
        webbrowser.open(URL_DESCARGA_VBCABLE)
        return {"ok": True, "url": URL_DESCARGA_VBCABLE}

    return app
