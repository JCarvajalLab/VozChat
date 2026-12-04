"""Servidor local FastAPI (127.0.0.1) con autenticación por token de sesión."""

from __future__ import annotations

import secrets
import threading
from collections import deque
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Annotated

from fastapi import Depends, FastAPI, Header, HTTPException, status
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from vozchat.audio.dispositivos import (
    buscar_vb_cable,
    listar_dispositivos_salida,
)
from vozchat.audio.reproductor import (
    ErrorReproduccion,
    calcular_nivel_audio,
    detener_reproduccion,
    reproducir_pcm,
)
from vozchat.config import Configuracion, LimitadorTasa, validar_texto
from vozchat.diagnostico import ejecutar_diagnostico
from vozchat.tts.edge import (
    ErrorTTS,
    decodificar_mp3,
    listar_voces_espanol_async,
    sintetizar_mp3_async,
    verificar_edge_tts_async,
)

WEB_DIR = Path(__file__).resolve().parent / "web"
FRASE_PRUEBA = "Hola, esto es VozChat"


@dataclass
class EstadoServidor:
    """Estado en memoria de la sesión activa de VozChat."""

    config: Configuracion = field(default_factory=Configuracion.desde_entorno)
    token: str = field(default_factory=lambda: secrets.token_urlsafe(32))
    voz: str = "es-MX-DaliaNeural"
    velocidad: float = 1.0
    volumen: float = 1.0
    salida_id: int | None = None
    monitor_id: int | None = None
    historial: deque[dict[str, str]] = field(default_factory=lambda: deque(maxlen=30))
    voces_cache: list[dict[str, str]] | None = None
    limitador: LimitadorTasa = field(init=False)

    def __post_init__(self) -> None:
        self.voz = self.config.default_voice
        self.limitador = LimitadorTasa(max_por_segundo=self.config.rate_limit_per_sec)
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
    usar_cable_input: bool = False


def crear_app(estado: EstadoServidor | None = None) -> FastAPI:
    """Construye la aplicación FastAPI local para VozChat."""
    estado_actual = estado or EstadoServidor()
    app = FastAPI(title="VozChat Local", docs_url=None, redoc_url=None, openapi_url=None)
    app.state.vozchat = estado_actual

    if WEB_DIR.exists():
        app.mount("/static", StaticFiles(directory=str(WEB_DIR)), name="static")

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
        try:
            dispositivos = listar_dispositivos_salida(
                estado_actual.config.cable_keyword, solo_principales=True
            )
        except Exception:  # noqa: BLE001
            dispositivos = []

        if revisar_tts or estado_actual.voces_cache is None:
            tts_ok = await verificar_edge_tts_async()
        else:
            tts_ok = True

        diagnostico = ejecutar_diagnostico(
            dispositivo_salida_id=estado_actual.salida_id,
            dispositivo_monitor_id=estado_actual.monitor_id,
            edge_tts_ok=tts_ok,
            dispositivos=dispositivos,
        )

        return {
            "config": {
                "voz": estado_actual.voz,
                "velocidad": estado_actual.velocidad,
                "volumen": estado_actual.volumen,
                "salida_id": estado_actual.salida_id,
                "monitor_id": estado_actual.monitor_id,
                "max_text_length": estado_actual.config.max_text_length,
            },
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
            "diagnostico": diagnostico,
            "historial": list(estado_actual.historial),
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

    async def _sintetizar_y_reproducir(
        texto_limpio: str,
        voz: str,
        velocidad: float,
        volumen: float,
    ) -> float:
        try:
            mp3_bytes = await sintetizar_mp3_async(texto_limpio, voz=voz, velocidad=velocidad)
            audio = decodificar_mp3(mp3_bytes)
        except (ValueError, ErrorTTS) as exc:
            raise HTTPException(
                status_code=status.HTTP_502_BAD_GATEWAY,
                detail=str(exc),
            ) from exc

        nivel = calcular_nivel_audio(audio.muestras)

        def _reproducir_en_hilo() -> None:
            try:
                reproducir_pcm(
                    audio.muestras,
                    frecuencia=audio.frecuencia,
                    dispositivo=estado_actual.salida_id,
                    bloquear=True,
                    volumen=volumen,
                    dispositivo_monitor=estado_actual.monitor_id,
                )
            except ErrorReproduccion as exc:
                print(f"[VozChat audio] {exc}", flush=True)

        threading.Thread(target=_reproducir_en_hilo, daemon=True).start()
        return nivel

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

        nivel = await _sintetizar_y_reproducir(texto_limpio, voz, velocidad, volumen)

        entrada = {
            "id": secrets.token_hex(4),
            "texto": texto_limpio,
            "voz": voz,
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
            "entrada": entrada,
            "historial": list(estado_actual.historial),
        }

    @app.post("/api/probar", dependencies=[Depends(verificar_token)])
    async def api_probar() -> dict[str, object]:
        nivel = await _sintetizar_y_reproducir(
            FRASE_PRUEBA,
            estado_actual.voz,
            estado_actual.velocidad,
            estado_actual.volumen,
        )
        return {"ok": True, "nivel": nivel, "texto": FRASE_PRUEBA}

    @app.post("/api/detener", dependencies=[Depends(verificar_token)])
    async def api_detener() -> dict[str, bool]:
        try:
            detener_reproduccion()
        except ErrorReproduccion:
            pass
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

        return {
            "ok": True,
            "config": {
                "voz": estado_actual.voz,
                "velocidad": estado_actual.velocidad,
                "volumen": estado_actual.volumen,
                "salida_id": estado_actual.salida_id,
                "monitor_id": estado_actual.monitor_id,
            },
        }

    @app.delete("/api/historial", dependencies=[Depends(verificar_token)])
    async def api_limpiar_historial() -> dict[str, bool]:
        estado_actual.historial.clear()
        return {"ok": True}

    return app
