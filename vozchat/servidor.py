"""Servidor local FastAPI (127.0.0.1) con autenticación por token de sesión."""

from __future__ import annotations

import hashlib
import json
import os
import re
import secrets
import shutil
import subprocess
import sys
import threading
import time
import webbrowser
from collections import deque
from collections.abc import Callable
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Annotated, Literal

from anyio import to_thread
from fastapi import Depends, FastAPI, Header, HTTPException, Request, status
from fastapi.responses import HTMLResponse, Response
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from vozchat import __version__
from vozchat.actualizaciones import (
    GITHUB_RELEASES_WEB,
    consultar_actualizacion_github,
    es_url_release_valida,
    estado_version_qwen,
)
from vozchat.audio.dictado import (
    GestorDictado,
    cerrar_worker_whisper,
    dictado_disponible,
    estado_instalacion_dictado,
    transcribir_archivo_audio,
)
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
    detener_reproduccion,
    normalizar_audio,
    reproducir_pcm,
)
from vozchat.cache import CacheAudio
from vozchat.cola import ColaMensajes, ElementoCola
from vozchat.config import Configuracion, LimitadorTasa, validar_texto
from vozchat.diagnostico import URL_DESCARGA_VBCABLE, ejecutar_diagnostico
from vozchat.diccionario import (
    REGLAS_POR_DEFECTO,
    aplicar_diccionario,
    cargar_diccionario,
    guardar_diccionario,
)
from vozchat.frases import FRASES_POR_DEFECTO, cargar_frases_rapidas, guardar_frases_rapidas
from vozchat.ortografia import sugerir_correcciones
from vozchat.rutas import (
    carpeta_cache,
    carpeta_qwen,
    carpeta_voces,
    carpeta_web,
    carpeta_whisper,
    directorio_datos,
    directorio_recursos,
    ruta_worker_whisper,
)
from vozchat.tts.edge import (
    AudioGenerado,
    ErrorTTS,
    decodificar_mp3,
    filtrar_voces,
    listar_voces_async,
    listar_voces_espanol_async,
    sintetizar_mp3_async,
    verificar_edge_tts_async,
)
from vozchat.tts.piper import piper_disponible, sintetizar_piper_pcm
from vozchat.tts.qwen import (
    buscar_voces_qwen,
    detectar_gpu_vram,
    detener_worker_qwen,
    estado_qwen,
    guardar_texto_referencia_qwen,
    leer_texto_referencia_qwen,
    precalentar_worker_qwen,
    sintetizar_qwen,
    validar_motor_qwen,
)

WEB_DIR = carpeta_web()
RAIZ_DIR = directorio_datos()
FRASE_PRUEBA = "Hola, esto es VozChat"
_EXTENSIONES_VOZ = {".wav", ".mp3", ".txt", ".onnx", ".json"}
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
    modo_motor: str = "tts"
    qwen_motor: str = "faster"
    voz_qwen: str | None = None
    siempre_visible: bool = False
    atajo_activo: bool = False
    hablar_epoch: int = 0
    sintesis_en_curso: bool = False
    sintesis_motor_activo: str = "tts"
    idioma_ui: Literal["es", "en"] = "es"
    filtro_voces: str = "es"
    hablar_al_dictar: bool = False
    previsualizando: bool = False
    cache_dir: Path | None = field(default_factory=carpeta_cache)
    frases_path: Path = field(default_factory=lambda: carpeta_cache() / "frases_rapidas.json")
    diccionario_path: Path = field(default_factory=lambda: carpeta_cache() / "diccionario.json")
    preferencias_path: Path = field(default_factory=lambda: carpeta_cache() / "preferencias.json")
    voces_dir: Path = field(default_factory=carpeta_voces)
    qwen_dir: Path = field(default_factory=carpeta_qwen)
    whisper_dir: Path = field(default_factory=carpeta_whisper)
    on_top_callback: Callable[[bool], None] | None = None
    minimizar_callback: Callable[[], None] | None = None
    salir_callback: Callable[[], None] | None = None
    elegir_ruta_qwen_callback: Callable[[], str | None] | None = None
    elegir_carpeta_voz_callback: Callable[[], str | None] | None = None
    elegir_archivos_voz_callback: Callable[[], list[str]] | None = None
    qwen_progreso: dict[str, object] = field(
        default_factory=lambda: {
            "activo": False,
            "porcentaje": 0,
            "mensaje": "",
            "error": None,
        }
    )
    qwen_install_proc: subprocess.Popen[bytes] | None = field(default=None, repr=False)
    qwen_install_cancelada: threading.Event = field(default_factory=threading.Event, repr=False)
    whisper_progreso: dict[str, object] = field(
        default_factory=lambda: {
            "activo": False,
            "porcentaje": 0,
            "mensaje": "",
            "error": None,
        }
    )
    whisper_install_proc: subprocess.Popen[bytes] | None = field(default=None, repr=False)
    whisper_install_cancelada: threading.Event = field(default_factory=threading.Event, repr=False)
    dictado: GestorDictado = field(default_factory=GestorDictado, repr=False)
    historial: deque[dict[str, str]] = field(default_factory=lambda: deque(maxlen=30))
    voces_cache: list[dict[str, object]] | None = None
    voces_globales_cache: list[dict[str, object]] | None = None
    actualizacion_cache: dict[str, object] | None = None
    frases_rapidas: list[str] = field(init=False)
    diccionario: dict[str, str] = field(init=False)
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
        self.diccionario = cargar_diccionario(self.diccionario_path)
        self._cargar_preferencias()
        self.mezclador = MezcladorMicrofono()
        self.cola = ColaMensajes(
            al_error=lambda exc: print(f"[VozChat audio] {exc}", flush=True),
            mezclador=self.mezclador,
            obtener_volumen=lambda: self.volumen,
        )
        if self.salida_id is None:
            try:
                cable = buscar_vb_cable(palabra_cable=self.config.cable_keyword)
                if cable is not None:
                    self.salida_id = cable.indice
            except Exception:  # noqa: BLE001
                self.salida_id = None

    def _cargar_preferencias(self) -> None:
        if not self.preferencias_path.exists():
            return
        try:
            datos = json.loads(self.preferencias_path.read_text(encoding="utf-8"))
        except Exception:  # noqa: BLE001
            return
        if isinstance(datos, dict):
            idioma = datos.get("idioma_ui")
            if idioma in ("es", "en"):
                self.idioma_ui = idioma
            filtro = datos.get("filtro_voces")
            if isinstance(filtro, str) and filtro.strip():
                self.filtro_voces = filtro.strip().lower()
            hablar_dict = datos.get("hablar_al_dictar")
            if isinstance(hablar_dict, bool):
                self.hablar_al_dictar = hablar_dict

    def guardar_preferencias(self) -> None:
        try:
            self.preferencias_path.parent.mkdir(parents=True, exist_ok=True)
            self.preferencias_path.write_text(
                json.dumps(
                    {
                        "idioma_ui": self.idioma_ui,
                        "filtro_voces": self.filtro_voces,
                        "hablar_al_dictar": self.hablar_al_dictar,
                    },
                    ensure_ascii=False,
                    indent=2,
                ),
                encoding="utf-8",
            )
        except OSError:
            pass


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
    voz_qwen: str | None = None
    desactivar_qwen: bool = False
    qwen_motor: Literal["faster", "standard"] | None = None
    idioma_ui: Literal["es", "en"] | None = None
    filtro_voces: str | None = None
    hablar_al_dictar: bool | None = None


class SolicitudFrases(BaseModel):
    frases: list[str] = Field(..., max_length=20)


class SolicitudDiccionario(BaseModel):
    reglas: dict[str, str] = Field(default_factory=dict)


class SolicitudModoMotor(BaseModel):
    modo: Literal["tts", "qwen"]


class SolicitudTextoQwen(BaseModel):
    nombre_voz: str = Field(..., min_length=1, max_length=200)
    ref_text: str = Field(default="", max_length=1500)


class SolicitudAutoTranscribirQwen(BaseModel):
    nombre_voz: str = Field(..., min_length=1, max_length=200)


class SolicitudOrtografia(BaseModel):
    texto: str = Field(default="", max_length=2000)


class SolicitudDictado(BaseModel):
    idioma: Literal["auto", "es", "en"] = "auto"


def _buscar_python_real() -> str | None:
    """Devuelve un ejecutable real de Python (evitando el alias WindowsApps de Microsoft Store)."""
    if not getattr(sys, "frozen", False):
        return sys.executable

    candidatos: list[str] = []

    py_launcher = shutil.which("py")
    if py_launcher:
        for flag in ("-3.11", "-3"):
            try:
                res = subprocess.run(
                    [py_launcher, flag, "-c", "import sys; print(sys.executable)"],
                    capture_output=True,
                    text=True,
                    timeout=5,
                    check=False,
                    creationflags=_SUBPROCESS_FLAGS,
                )
                if res.returncode == 0 and res.stdout.strip():
                    candidatos.append(res.stdout.strip().splitlines()[0])
            except Exception:  # noqa: BLE001
                pass

    for carpeta in os.environ.get("PATH", "").split(os.pathsep):
        carpeta = carpeta.strip().strip('"')
        if not carpeta or "windowsapps" in carpeta.lower():
            continue
        for nombre in ("python.exe", "python3.11.exe", "python3.exe", "python"):
            ruta = Path(carpeta) / nombre
            if ruta.is_file():
                candidatos.append(str(ruta))

    local_app = os.environ.get("LOCALAPPDATA", "")
    for ver in ("Python311", "Python312", "Python310", "Python313"):
        if local_app:
            candidatos.append(str(Path(local_app) / "Programs" / "Python" / ver / "python.exe"))
        candidatos.append(f"C:/Program Files/{ver}/python.exe")
        candidatos.append(f"C:/{ver}/python.exe")

    vistos: set[str] = set()
    for cand in candidatos:
        norm = os.path.normcase(os.path.abspath(cand))
        if norm in vistos or "windowsapps" in norm:
            continue
        vistos.add(norm)
        if not Path(cand).is_file():
            continue
        try:
            res = subprocess.run(
                [cand, "-c", "import sys, venv"],
                capture_output=True,
                text=True,
                timeout=5,
                check=False,
                creationflags=_SUBPROCESS_FLAGS,
            )
            if res.returncode == 0:
                return cand
        except Exception:  # noqa: BLE001
            continue

    return None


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
        return HTMLResponse(html, headers={"Cache-Control": "no-store"})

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
        qwen_info = estado_qwen(estado_actual.voces_dir)
        dictado_info = estado_instalacion_dictado(estado_actual.whisper_dir)
        diagnostico = ejecutar_diagnostico(
            dispositivo_salida_id=estado_actual.salida_id,
            dispositivo_monitor_id=estado_actual.monitor_id,
            edge_tts_ok=tts_ok,
            dispositivos=dispositivos,
            piper_ok=piper_ok,
            qwen_info=qwen_info,
            microfono_nombre=micro_activo.nombre if micro_activo else None,
            microfono_silenciado=estado_actual.microfono_silenciado,
            dictado_info=dictado_info,
            idioma=estado_actual.idioma_ui,
        )

        return {
            "version": __version__,
            "qwen_actualizacion": estado_version_qwen(estado_actual.qwen_dir),
            "config": {
                "voz": estado_actual.voz,
                "velocidad": estado_actual.velocidad,
                "volumen": estado_actual.volumen,
                "salida_id": estado_actual.salida_id,
                "monitor_id": estado_actual.monitor_id,
                "microfono_id": estado_actual.microfono_id,
                "microfono_silenciado": estado_actual.microfono_silenciado,
                "mezclador_activo": estado_actual.mezclador.esta_activo(),
                "modo_motor": estado_actual.modo_motor,
                "qwen_motor": estado_actual.qwen_motor,
                "voz_qwen": estado_actual.voz_qwen,
                "siempre_visible": estado_actual.siempre_visible,
                "atajo_activo": estado_actual.atajo_activo,
                "idioma_ui": estado_actual.idioma_ui,
                "filtro_voces": estado_actual.filtro_voces,
                "hablar_al_dictar": estado_actual.hablar_al_dictar,
                "max_text_length": estado_actual.config.max_text_length,
            },
            "qwen": qwen_info,
            "dictado": dictado_info,
            "cola": {
                "pendientes": estado_actual.cola.pendientes(),
                "reproduciendo": (
                    estado_actual.cola.esta_reproduciendo() or estado_actual.previsualizando
                ),
            },
            "frases_rapidas": list(estado_actual.frases_rapidas),
            "diccionario": dict(estado_actual.diccionario),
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

    @app.get("/api/cola", dependencies=[Depends(verificar_token)])
    async def obtener_estado_cola() -> dict[str, object]:
        return {
            "pendientes": estado_actual.cola.pendientes(),
            "reproduciendo": (
                estado_actual.cola.esta_reproduciendo() or estado_actual.previsualizando
            ),
            "sintetizando": estado_actual.sintesis_en_curso,
        }

    @app.get("/api/microfono/nivel", dependencies=[Depends(verificar_token)])
    async def obtener_nivel_microfono() -> dict[str, object]:
        return {
            "activo": estado_actual.mezclador.esta_activo(),
            "silenciado": estado_actual.microfono_silenciado,
            "nivel": estado_actual.mezclador.nivel_microfono(),
        }

    @app.get("/api/voces", dependencies=[Depends(verificar_token)])
    async def obtener_voces(filtro: str | None = None) -> dict[str, object]:
        clave_filtro = (filtro if filtro is not None else estado_actual.filtro_voces or "es").strip().lower()
        if clave_filtro in ("", "es"):
            if estado_actual.voces_cache is None:
                try:
                    estado_actual.voces_cache = await listar_voces_espanol_async()
                except Exception as exc:  # noqa: BLE001
                    raise HTTPException(
                        status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                        detail=f"No se pudieron obtener las voces: {exc}",
                    ) from exc
            return {"voces": estado_actual.voces_cache, "filtro": "es"}

        if estado_actual.voces_globales_cache is None:
            try:
                estado_actual.voces_globales_cache = await listar_voces_async("todos")
            except Exception as exc:  # noqa: BLE001
                raise HTTPException(
                    status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                    detail=f"No se pudieron obtener las voces: {exc}",
                ) from exc
        return {
            "voces": filtrar_voces(estado_actual.voces_globales_cache, clave_filtro),
            "filtro": clave_filtro,
        }

    async def _sintetizar_con_respaldo(
        texto_limpio: str,
        voz: str,
        velocidad: float,
    ) -> tuple[AudioGenerado, str, bool]:
        voz_qwen = estado_actual.voz_qwen
        if voz_qwen:
            voz_item = next(
                (v for v in buscar_voces_qwen(estado_actual.voces_dir) if v.nombre == voz_qwen),
                None,
            )
            ref_txt = leer_texto_referencia_qwen(voz_item.ruta_audio) if voz_item else ""
            hash_ref = hashlib.sha256(ref_txt.encode("utf-8")).hexdigest()[:8]
            clave_qwen = estado_actual.cache.construir_clave(
                f"qwen:{estado_actual.qwen_motor}:{voz_qwen}:{hash_ref}",
                "es",
                velocidad,
                texto_limpio,
            )
            qwen_cache = estado_actual.cache.obtener(clave_qwen)
            if qwen_cache is not None and calcular_nivel_audio(qwen_cache.muestras) >= 0.01:
                return qwen_cache, "qwen", True
            try:
                idioma_qwen = "English" if estado_actual.idioma_ui == "en" else "Spanish"
                audio_qwen = await to_thread.run_sync(
                    sintetizar_qwen,
                    texto_limpio,
                    voz_qwen,
                    estado_actual.voces_dir,
                    idioma_qwen,
                    estado_actual.qwen_motor,
                )
            except ErrorTTS as exc_qwen:
                raise HTTPException(
                    status_code=status.HTTP_502_BAD_GATEWAY,
                    detail=str(exc_qwen),
                ) from exc_qwen
            if calcular_nivel_audio(audio_qwen.muestras) < 0.01:
                raise HTTPException(
                    status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                    detail=(
                        "Qwen3 generó silencio para ese texto. "
                        "Prueba escribirlo tal como suena en español (ej. '¡Dou!' en vez de '¡D'oh!')."
                    ),
                )
            estado_actual.cache.guardar(clave_qwen, audio_qwen)
            return audio_qwen, "qwen", False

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

        return audio_base, motor, desde_cache

    async def _sintetizar_y_reproducir(
        texto_limpio: str,
        voz: str,
        velocidad: float,
        volumen: float,
        epoch: int | None = None,
    ) -> tuple[float, int, str, bool, float, bool]:
        inicio = time.perf_counter()
        estado_actual.sintesis_en_curso = True
        estado_actual.sintesis_motor_activo = "qwen" if estado_actual.voz_qwen else "tts"
        try:
            audio, motor, desde_cache = await _sintetizar_con_respaldo(
                texto_limpio, voz=voz, velocidad=velocidad
            )
        except HTTPException:
            if epoch is not None and epoch != estado_actual.hablar_epoch:
                return 0.0, estado_actual.cola.pendientes(), estado_actual.sintesis_motor_activo, False, 0.0, True
            raise
        finally:
            estado_actual.sintesis_en_curso = False

        if epoch is not None and epoch != estado_actual.hablar_epoch:
            return 0.0, estado_actual.cola.pendientes(), motor, False, 0.0, True

        tiempo_s = round(time.perf_counter() - inicio, 2)
        audio_eq = AudioGenerado(
            muestras=normalizar_audio(audio.muestras),
            frecuencia=audio.frecuencia,
        )
        nivel = calcular_nivel_audio(audio_eq.muestras)
        pendientes = estado_actual.cola.encolar(
            ElementoCola(
                audio=audio_eq,
                salida_id=estado_actual.salida_id,
                volumen=volumen,
                monitor_id=estado_actual.monitor_id,
            )
        )
        return nivel, pendientes, motor, desde_cache, tiempo_s, False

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

        if estado_actual.modo_motor == "qwen" and not estado_actual.voz_qwen:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Seleccione la voz clonada.",
            )

        voz = body.voz or estado_actual.voz
        velocidad = body.velocidad if body.velocidad is not None else estado_actual.velocidad
        volumen = body.volumen if body.volumen is not None else estado_actual.volumen

        estado_actual.hablar_epoch += 1
        mi_epoch = estado_actual.hablar_epoch
        texto_sintesis = aplicar_diccionario(texto_limpio, estado_actual.diccionario)

        nivel, pendientes, motor, desde_cache, tiempo_s, cancelado = await _sintetizar_y_reproducir(
            texto_sintesis, voz, velocidad, volumen, epoch=mi_epoch
        )
        if cancelado:
            return {
                "ok": True,
                "cancelado": True,
                "pendientes": pendientes,
                "motor": motor,
                "historial": list(estado_actual.historial),
            }

        if motor == "qwen" and estado_actual.voz_qwen:
            etiqueta_voz = f"Qwen3: {estado_actual.voz_qwen}"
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
            "cancelado": False,
            "nivel": nivel,
            "pendientes": pendientes,
            "motor": motor,
            "desde_cache": desde_cache,
            "tiempo_s": tiempo_s,
            "entrada": entrada,
            "historial": list(estado_actual.historial),
        }

    def _resolver_dispositivo_preview() -> tuple[int, str]:
        dispositivos = listar_dispositivos_salida()
        por_id = {d.indice: d for d in dispositivos}
        salida_dev = por_id.get(estado_actual.salida_id) if estado_actual.salida_id is not None else None
        salida_es_cable = bool(salida_dev and salida_dev.es_vb_cable)

        if estado_actual.monitor_id is not None:
            mon = por_id.get(estado_actual.monitor_id)
            if mon is not None and not mon.es_vb_cable and not (salida_es_cable and mon.indice == estado_actual.salida_id):
                return mon.indice, mon.nombre

        candidatos = [d for d in dispositivos if not d.es_vb_cable and not d.es_virtual]
        for dev in candidatos:
            if dev.es_predeterminado:
                return dev.indice, dev.nombre
        if candidatos:
            return candidatos[0].indice, candidatos[0].nombre
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=(
                "No local speaker or headphone output found (other than VB-Cable) to preview."
                if estado_actual.idioma_ui == "en"
                else "No se encontró un altavoz o audífono local distinto de VB-Cable para probar."
            ),
        )

    @app.post("/api/previsualizar", dependencies=[Depends(verificar_token)])
    async def api_previsualizar(body: SolicitudHablar) -> dict[str, object]:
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

        if estado_actual.modo_motor == "qwen" and not estado_actual.voz_qwen:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Seleccione la voz clonada.",
            )

        preview_id, preview_nombre = _resolver_dispositivo_preview()
        voz = body.voz or estado_actual.voz
        velocidad = body.velocidad if body.velocidad is not None else estado_actual.velocidad
        volumen = body.volumen if body.volumen is not None else estado_actual.volumen

        estado_actual.hablar_epoch += 1
        mi_epoch = estado_actual.hablar_epoch
        texto_sintesis = aplicar_diccionario(texto_limpio, estado_actual.diccionario)

        inicio = time.perf_counter()
        estado_actual.sintesis_en_curso = True
        estado_actual.sintesis_motor_activo = "qwen" if estado_actual.voz_qwen else "tts"
        try:
            audio, motor, desde_cache = await _sintetizar_con_respaldo(
                texto_sintesis, voz=voz, velocidad=velocidad
            )
        except HTTPException:
            if mi_epoch != estado_actual.hablar_epoch:
                return {"ok": True, "cancelado": True}
            raise
        finally:
            estado_actual.sintesis_en_curso = False

        if mi_epoch != estado_actual.hablar_epoch:
            return {"ok": True, "cancelado": True}

        tiempo_s = round(time.perf_counter() - inicio, 2)
        audio_eq = AudioGenerado(
            muestras=normalizar_audio(audio.muestras),
            frecuencia=audio.frecuencia,
        )

        try:
            detener_reproduccion()
        except ErrorReproduccion:
            pass

        def _reproducir_preview() -> None:
            estado_actual.previsualizando = True
            try:
                reproducir_pcm(
                    audio_eq.muestras,
                    audio_eq.frecuencia,
                    dispositivo=preview_id,
                    bloquear=True,
                    volumen=volumen,
                    obtener_volumen=lambda: estado_actual.volumen,
                )
            except Exception as exc:  # noqa: BLE001
                print(f"[VozChat preview] {exc}", flush=True)
            finally:
                estado_actual.previsualizando = False

        threading.Thread(target=_reproducir_preview, daemon=True).start()
        return {
            "ok": True,
            "cancelado": False,
            "motor": motor,
            "desde_cache": desde_cache,
            "tiempo_s": tiempo_s,
            "dispositivo": preview_nombre,
        }

    @app.post("/api/probar", dependencies=[Depends(verificar_token)])
    async def api_probar() -> dict[str, object]:
        nivel, pendientes, motor, _, _, _ = await _sintetizar_y_reproducir(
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
    async def api_detener() -> dict[str, object]:
        habia_reproduccion = (
            estado_actual.cola.esta_reproduciendo()
            or estado_actual.cola.pendientes() > 0
            or estado_actual.previsualizando
        )
        habia_sintesis = estado_actual.sintesis_en_curso
        estado_actual.hablar_epoch += 1
        estado_actual.sintesis_en_curso = False
        estado_actual.previsualizando = False
        estado_actual.cola.limpiar_y_detener()
        try:
            detener_reproduccion()
        except ErrorReproduccion:
            pass
        if habia_sintesis and estado_actual.sintesis_motor_activo == "qwen":
            await to_thread.run_sync(detener_worker_qwen)
        return {
            "ok": True,
            "detenido": bool(habia_reproduccion or habia_sintesis),
            "cancelo_sintesis": habia_sintesis,
        }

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

        if body.qwen_motor is not None:
            permitido, detalle_vram = validar_motor_qwen(body.qwen_motor)
            if not permitido:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=detalle_vram,
                )
            if body.qwen_motor != estado_actual.qwen_motor:
                estado_actual.qwen_motor = body.qwen_motor
                await to_thread.run_sync(detener_worker_qwen)

        if body.desactivar_qwen:
            estado_actual.voz_qwen = None
            await to_thread.run_sync(detener_worker_qwen)
        elif body.voz_qwen is not None:
            estado_actual.voz_qwen = body.voz_qwen.strip() or None
            if estado_actual.voz_qwen:
                estado_actual.modo_motor = "qwen"

        prefs_cambiadas = False
        if body.idioma_ui is not None and body.idioma_ui != estado_actual.idioma_ui:
            estado_actual.idioma_ui = body.idioma_ui
            prefs_cambiadas = True
        if body.filtro_voces is not None:
            nuevo_filtro = body.filtro_voces.strip().lower() or "es"
            if nuevo_filtro != estado_actual.filtro_voces:
                estado_actual.filtro_voces = nuevo_filtro
                prefs_cambiadas = True
        if body.hablar_al_dictar is not None and body.hablar_al_dictar != estado_actual.hablar_al_dictar:
            estado_actual.hablar_al_dictar = body.hablar_al_dictar
            prefs_cambiadas = True
        if prefs_cambiadas:
            estado_actual.guardar_preferencias()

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
                "modo_motor": estado_actual.modo_motor,
                "qwen_motor": estado_actual.qwen_motor,
                "voz_qwen": estado_actual.voz_qwen,
                "siempre_visible": estado_actual.siempre_visible,
                "idioma_ui": estado_actual.idioma_ui,
                "filtro_voces": estado_actual.filtro_voces,
                "hablar_al_dictar": estado_actual.hablar_al_dictar,
            },
        }

    @app.post("/api/motor/modo", dependencies=[Depends(verificar_token)])
    async def api_cambiar_modo_motor(body: SolicitudModoMotor) -> dict[str, object]:
        """Activa una pestaña de motor y libera o pre-calienta en memoria según corresponda."""
        estado_actual.modo_motor = body.modo
        if body.modo != "qwen":
            estado_actual.voz_qwen = None
            await to_thread.run_sync(detener_worker_qwen)
        else:
            precalentar_worker_qwen(
                estado_actual.voces_dir,
                motor=estado_actual.qwen_motor,
            )

        return {
            "ok": True,
            "modo": body.modo,
            "qwen_motor": estado_actual.qwen_motor,
            "voz_qwen": estado_actual.voz_qwen,
        }

    @app.post("/api/qwen/ref-text", dependencies=[Depends(verificar_token)])
    async def api_guardar_ref_text_qwen(body: SolicitudTextoQwen) -> dict[str, object]:
        """Guarda o limpia el texto de referencia (.txt) de un clip para modo ICL."""
        try:
            guardar_texto_referencia_qwen(
                body.nombre_voz.strip(),
                body.ref_text,
                estado_actual.voces_dir,
            )
        except ErrorTTS as exc:
            raise HTTPException(status_code=404, detail=str(exc)) from exc
        return {
            "ok": True,
            "nombre_voz": body.nombre_voz.strip(),
            "ref_text": body.ref_text.strip(),
        }

    @app.post("/api/qwen/auto-transcribir", dependencies=[Depends(verificar_token)])
    async def api_auto_transcribir_qwen(body: SolicitudAutoTranscribirQwen) -> dict[str, object]:
        """Usa Whisper local para transcribir un clip de voces/ y guardar su .txt ICL."""
        nombre = body.nombre_voz.strip()
        voces = buscar_voces_qwen(estado_actual.voces_dir)
        voz = next((v for v in voces if v.nombre == nombre), None)
        if voz is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"No se encontró el clip '{nombre}' (.wav/.mp3) en voces/.",
            )
        if not dictado_disponible(estado_actual.whisper_dir):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=(
                    "Whisper is not installed. Install it from the Status tab."
                    if estado_actual.idioma_ui == "en"
                    else "Whisper no está instalado. Instálalo desde la pestaña Estado."
                ),
            )
        try:
            texto = await to_thread.run_sync(
                transcribir_archivo_audio,
                voz.ruta_audio,
                estado_actual.whisper_dir,
                estado_actual.idioma_ui,
                list(estado_actual.diccionario.keys()),
            )
        except Exception as exc:  # noqa: BLE001
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Error al transcribir el clip: {exc}",
            ) from exc

        if texto.strip():
            guardar_texto_referencia_qwen(nombre, texto, estado_actual.voces_dir)
        return {
            "ok": True,
            "nombre_voz": nombre,
            "ref_text": texto.strip(),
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

    @app.post("/api/frases/restablecer", dependencies=[Depends(verificar_token)])
    async def api_restablecer_frases() -> dict[str, object]:
        estado_actual.frases_rapidas = guardar_frases_rapidas(
            estado_actual.frases_path, list(FRASES_POR_DEFECTO)
        )
        return {"ok": True, "frases": list(estado_actual.frases_rapidas)}

    @app.get("/api/diccionario", dependencies=[Depends(verificar_token)])
    async def api_obtener_diccionario() -> dict[str, dict[str, str]]:
        return {"reglas": dict(estado_actual.diccionario)}

    @app.put("/api/diccionario", dependencies=[Depends(verificar_token)])
    async def api_guardar_diccionario(body: SolicitudDiccionario) -> dict[str, object]:
        estado_actual.diccionario = guardar_diccionario(
            estado_actual.diccionario_path, body.reglas
        )
        return {"ok": True, "reglas": dict(estado_actual.diccionario)}

    @app.post("/api/diccionario/restablecer", dependencies=[Depends(verificar_token)])
    async def api_restablecer_diccionario() -> dict[str, object]:
        estado_actual.diccionario = guardar_diccionario(
            estado_actual.diccionario_path, dict(REGLAS_POR_DEFECTO)
        )
        return {"ok": True, "reglas": dict(estado_actual.diccionario)}

    @app.post("/api/ortografia", dependencies=[Depends(verificar_token)])
    async def api_ortografia(body: SolicitudOrtografia) -> dict[str, object]:
        recortado = body.texto[: estado_actual.config.max_text_length]
        return {"sugerencias": sugerir_correcciones(recortado)}

    @app.delete("/api/historial", dependencies=[Depends(verificar_token)])
    async def api_limpiar_historial() -> dict[str, bool]:
        estado_actual.historial.clear()
        return {"ok": True}

    @app.post("/api/cache/limpiar", dependencies=[Depends(verificar_token)])
    async def api_limpiar_cache() -> dict[str, object]:
        eliminados = estado_actual.cache.limpiar_todo()
        return {"ok": True, "eliminados": eliminados}

    @app.post("/api/sistema/minimizar", dependencies=[Depends(verificar_token)])
    async def api_minimizar_ventana() -> dict[str, bool]:
        if estado_actual.minimizar_callback is not None:
            try:
                estado_actual.minimizar_callback()
            except Exception:  # noqa: BLE001
                pass
        return {"ok": True}

    @app.post("/api/sistema/salir", dependencies=[Depends(verificar_token)])
    async def api_salir_app() -> dict[str, bool]:
        estado_actual.dictado.detener(mezclador=estado_actual.mezclador)
        await to_thread.run_sync(cerrar_worker_whisper)
        estado_actual.cola.limpiar_y_detener()
        estado_actual.mezclador.detener()
        await to_thread.run_sync(detener_worker_qwen)
        if estado_actual.salir_callback is not None:
            threading.Timer(0.12, estado_actual.salir_callback).start()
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
            "qwen": estado_qwen(estado_actual.voces_dir),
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
                detail="La carpeta no contiene archivos .wav, .mp3, .txt, .onnx o .json.",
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
            "qwen": estado_qwen(estado_actual.voces_dir),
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
                detail="No se seleccionaron archivos válidos (.wav, .mp3, .txt, .onnx o .json).",
            )

        return {
            "ok": True,
            "archivos": copiados,
            "qwen": estado_qwen(estado_actual.voces_dir),
        }

    @app.get("/api/qwen/descargar-instalador", dependencies=[Depends(verificar_token)])
    async def api_descargar_instalador_qwen() -> Response:
        bat_path = directorio_recursos() / "instalar_qwen.bat"
        if not bat_path.exists():
            bat_path = RAIZ_DIR / "instalar_qwen.bat"
        if not bat_path.exists():
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="No se encontró instalar_qwen.bat.",
            )
        return Response(
            content=bat_path.read_bytes(),
            media_type="application/octet-stream",
            headers={"Content-Disposition": 'attachment; filename="instalar_qwen.bat"'},
        )

    @app.post("/api/qwen/guardar-instalador", dependencies=[Depends(verificar_token)])
    async def api_guardar_instalador_qwen() -> dict[str, object]:
        bat_path = directorio_recursos() / "instalar_qwen.bat"
        if not bat_path.exists():
            bat_path = RAIZ_DIR / "instalar_qwen.bat"
        if not bat_path.exists():
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="No se encontró instalar_qwen.bat.",
            )

        if estado_actual.elegir_ruta_qwen_callback is None:
            return {"ok": True, "usar_descarga_web": True}

        ruta_str = await to_thread.run_sync(estado_actual.elegir_ruta_qwen_callback)
        if not ruta_str:
            return {"ok": False, "cancelado": True}

        destino = Path(ruta_str)
        if destino.suffix.lower() != ".bat":
            destino = destino.with_suffix(".bat")
        destino.parent.mkdir(parents=True, exist_ok=True)
        destino.write_bytes(bat_path.read_bytes())
        return {"ok": True, "ruta": str(destino)}

    @app.post("/api/qwen/desinstalar", dependencies=[Depends(verificar_token)])
    async def api_desinstalar_qwen() -> dict[str, object]:
        detener_worker_qwen()
        estado_actual.voz_qwen = None
        if estado_actual.qwen_dir.exists():
            shutil.rmtree(estado_actual.qwen_dir)
        estado_actual.qwen_progreso = {
            "activo": False,
            "porcentaje": 0,
            "mensaje": "",
            "error": None,
        }
        return {"ok": True}

    def _ejecutar_paso_qwen(
        cmd: list[str],
        pct_inicio: int,
        pct_fin: int,
        msg: str,
        duracion_est_s: float = 15.0,
    ) -> None:
        if estado_actual.qwen_install_cancelada.is_set():
            raise InterruptedError("Instalación cancelada por el usuario.")
        estado_actual.qwen_progreso = {
            "activo": True,
            "porcentaje": pct_inicio,
            "mensaje": msg,
            "error": None,
        }
        proc = subprocess.Popen(
            cmd,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            creationflags=_SUBPROCESS_FLAGS,
        )
        estado_actual.qwen_install_proc = proc
        t0 = time.monotonic()
        try:
            while proc.poll() is None:
                if estado_actual.qwen_install_cancelada.is_set():
                    _matar_arbol_proceso(proc)
                    raise InterruptedError("Instalación cancelada por el usuario.")
                transcurrido = time.monotonic() - t0
                avance = 1.0 - (2.718281828 ** (-transcurrido / max(2.0, duracion_est_s)))
                pct = min(pct_fin - 1, pct_inicio + int((pct_fin - pct_inicio) * avance))
                estado_actual.qwen_progreso = {
                    "activo": True,
                    "porcentaje": pct,
                    "mensaje": msg,
                    "error": None,
                }
                time.sleep(0.35)
            if estado_actual.qwen_install_cancelada.is_set():
                raise InterruptedError("Instalación cancelada por el usuario.")
            if proc.returncode != 0:
                raise subprocess.CalledProcessError(proc.returncode, cmd)
        finally:
            if estado_actual.qwen_install_proc is proc:
                estado_actual.qwen_install_proc = None

    def _matar_arbol_proceso(proc: subprocess.Popen[bytes] | None) -> None:
        if proc is None:
            return
        try:
            if sys.platform == "win32":
                subprocess.run(
                    ["taskkill", "/F", "/T", "/PID", str(proc.pid)],
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL,
                    check=False,
                    creationflags=_SUBPROCESS_FLAGS,
                )
            else:
                proc.kill()
            proc.wait(timeout=3)
        except Exception:  # noqa: BLE001
            pass

    def _obtener_uv_exe(
        cancelada: threading.Event | None = None,
        al_progreso: Callable[[int, str], None] | None = None,
    ) -> Path | None:
        local_uv = estado_actual.qwen_dir.parent / ".tools" / "uv.exe"
        if local_uv.is_file():
            return local_uv
        en_path = shutil.which("uv")
        if en_path:
            return Path(en_path)
        try:
            import io
            import urllib.request
            import zipfile

            en = estado_actual.idioma_ui == "en"
            msg = (
                "Downloading portable Python 3.11 manager (uv)..."
                if en
                else "Descargando gestor Python 3.11 portátil (uv)..."
            )
            if al_progreso is not None:
                al_progreso(3, msg)
            else:
                estado_actual.qwen_progreso = {
                    "activo": True,
                    "porcentaje": 3,
                    "mensaje": msg,
                    "error": None,
                }
            local_uv.parent.mkdir(parents=True, exist_ok=True)
            url_uv = "https://github.com/astral-sh/uv/releases/latest/download/uv-x86_64-pc-windows-msvc.zip"
            with urllib.request.urlopen(url_uv, timeout=30) as resp:  # noqa: S310
                datos = resp.read()
            ev = cancelada or estado_actual.qwen_install_cancelada
            if ev.is_set():
                return None
            with zipfile.ZipFile(io.BytesIO(datos)) as zf:
                for miembro in zf.namelist():
                    if miembro.lower().endswith("uv.exe"):
                        local_uv.write_bytes(zf.read(miembro))
                        return local_uv
        except Exception:  # noqa: BLE001
            return None
        return None

    def _instalar_qwen_worker() -> None:
        qwen_dir = estado_actual.qwen_dir
        python_sys = _buscar_python_real()
        uv_exe = None if python_sys else _obtener_uv_exe()
        if not python_sys and not uv_exe:
            en = estado_actual.idioma_ui == "en"
            estado_actual.qwen_progreso = {
                "activo": False,
                "porcentaje": 0,
                "mensaje": "",
                "error": (
                    "Python 3.11 was not found and portable uv could not be downloaded. "
                    "Install Python 3.11 from python.org/downloads (check 'Add Python to PATH') and try again."
                    if en
                    else "No se encontró Python 3.11 ni se pudo descargar el gestor portátil uv. "
                    "Instala Python 3.11 desde python.org/downloads (marca 'Add Python to PATH') e inténtalo de nuevo."
                ),
            }
            return

        marcador = qwen_dir / ".instalando"
        try:
            qwen_dir.mkdir(parents=True, exist_ok=True)
            marcador.write_text("1", encoding="utf-8")

            cmd_venv = (
                [python_sys, "-m", "venv", str(qwen_dir)]
                if python_sys
                else [str(uv_exe), "venv", "--python", "3.11", str(qwen_dir), "--seed"]
            )
            _ejecutar_paso_qwen(
                cmd_venv,
                5,
                20,
                "Creando entorno aislado Python 3.11 (.venv-qwen)...",
                duracion_est_s=10.0 if uv_exe else 6.0,
            )
            py_qwen = str(qwen_dir / "Scripts" / "python.exe")
            pip_qwen = str(qwen_dir / "Scripts" / "pip.exe")

            _ejecutar_paso_qwen(
                [py_qwen, "-m", "pip", "install", "--upgrade", "pip", "-q"],
                20,
                32,
                "Actualizando pip en .venv-qwen...",
                duracion_est_s=8.0,
            )

            _ejecutar_paso_qwen(
                [
                    pip_qwen,
                    "install",
                    "torch==2.6.0",
                    "torchaudio==2.6.0",
                    "--extra-index-url",
                    "https://download.pytorch.org/whl/cu124",
                ],
                32,
                75,
                "Descargando PyTorch CUDA 12.4 (~2.5 GB)...",
                duracion_est_s=75.0,
            )

            gpu_info = detectar_gpu_vram()
            if gpu_info.get("recomendacion") == "faster":
                _ejecutar_paso_qwen(
                    [pip_qwen, "install", "faster-qwen3-tts", "transformers==5.15.1", "soundfile"],
                    75,
                    99,
                    "Instalando faster-qwen3-tts (CUDA Graphs)...",
                    duracion_est_s=25.0,
                )
            else:
                _ejecutar_paso_qwen(
                    [pip_qwen, "install", "-U", "qwen-tts", "soundfile"],
                    75,
                    99,
                    "Instalando qwen-tts estándar y soundfile...",
                    duracion_est_s=25.0,
                )

            if marcador.exists():
                marcador.unlink()
            estado_actual.qwen_progreso = {
                "activo": False,
                "porcentaje": 100,
                "mensaje": "Qwen3-TTS instalado correctamente.",
                "error": None,
            }
        except InterruptedError:
            shutil.rmtree(qwen_dir, ignore_errors=True)
            estado_actual.qwen_progreso = {
                "activo": False,
                "porcentaje": 0,
                "mensaje": "Instalación cancelada y archivos eliminados.",
                "error": None,
            }
        except Exception as exc:  # noqa: BLE001
            shutil.rmtree(qwen_dir, ignore_errors=True)
            estado_actual.qwen_progreso = {
                "activo": False,
                "porcentaje": 0,
                "mensaje": "",
                "error": f"Error al instalar Qwen3-TTS: {exc}",
            }
        finally:
            if marcador.exists():
                try:
                    marcador.unlink()
                except OSError:
                    pass

    @app.post("/api/qwen/instalar", dependencies=[Depends(verificar_token)])
    async def api_instalar_qwen() -> dict[str, object]:
        if estado_actual.qwen_progreso.get("activo"):
            return {"ok": True, "progreso": estado_actual.qwen_progreso}
        estado_actual.qwen_install_cancelada.clear()
        estado_actual.qwen_progreso = {
            "activo": True,
            "porcentaje": 5,
            "mensaje": "Iniciando instalación de Qwen3-TTS...",
            "error": None,
        }
        threading.Thread(target=_instalar_qwen_worker, daemon=True).start()
        return {"ok": True, "progreso": estado_actual.qwen_progreso}

    @app.post("/api/qwen/cancelar-instalacion", dependencies=[Depends(verificar_token)])
    async def api_cancelar_instalacion_qwen() -> dict[str, object]:
        estado_actual.qwen_install_cancelada.set()
        _matar_arbol_proceso(estado_actual.qwen_install_proc)
        estado_actual.qwen_install_proc = None
        if estado_actual.qwen_dir.exists():
            shutil.rmtree(estado_actual.qwen_dir, ignore_errors=True)
        estado_actual.qwen_progreso = {
            "activo": False,
            "porcentaje": 0,
            "mensaje": "Instalación cancelada y archivos eliminados.",
            "error": None,
        }
        return {"ok": True, "progreso": estado_actual.qwen_progreso}

    @app.get("/api/qwen/progreso", dependencies=[Depends(verificar_token)])
    async def api_progreso_qwen() -> dict[str, object]:
        return dict(estado_actual.qwen_progreso)

    def _actualizar_qwen_worker() -> None:
        qwen_dir = estado_actual.qwen_dir
        pip_qwen = qwen_dir / "Scripts" / "pip.exe"
        if not pip_qwen.exists():
            estado_actual.qwen_progreso = {
                "activo": False,
                "porcentaje": 0,
                "mensaje": "",
                "error": "No existe .venv-qwen instalado para actualizar.",
            }
            return

        def _set(pct: int, msg: str) -> None:
            estado_actual.qwen_progreso = {
                "activo": True,
                "porcentaje": pct,
                "mensaje": msg,
                "error": None,
            }

        try:
            detener_worker_qwen()
            gpu_info = detectar_gpu_vram()
            if gpu_info.get("recomendacion") == "faster":
                _set(40, "Actualizando faster-qwen3-tts en .venv-qwen...")
                subprocess.run(
                    [
                        str(pip_qwen),
                        "install",
                        "-U",
                        "faster-qwen3-tts",
                        "transformers==5.15.1",
                        "soundfile",
                    ],
                    check=True,
                    creationflags=_SUBPROCESS_FLAGS,
                )
            else:
                _set(40, "Actualizando qwen-tts en .venv-qwen...")
                subprocess.run(
                    [str(pip_qwen), "install", "-U", "qwen-tts", "soundfile"],
                    check=True,
                    creationflags=_SUBPROCESS_FLAGS,
                )
            estado_actual.qwen_progreso = {
                "activo": False,
                "porcentaje": 100,
                "mensaje": "Qwen3-TTS actualizado correctamente.",
                "error": None,
            }
        except Exception as exc:  # noqa: BLE001
            estado_actual.qwen_progreso = {
                "activo": False,
                "porcentaje": 0,
                "mensaje": "",
                "error": f"Error al actualizar Qwen3-TTS: {exc}",
            }

    @app.post("/api/qwen/actualizar", dependencies=[Depends(verificar_token)])
    async def api_actualizar_qwen() -> dict[str, object]:
        if estado_actual.qwen_progreso.get("activo"):
            return {"ok": True, "progreso": estado_actual.qwen_progreso}
        estado_actual.qwen_progreso = {
            "activo": True,
            "porcentaje": 10,
            "mensaje": "Iniciando actualización de Qwen3-TTS...",
            "error": None,
        }
        threading.Thread(target=_actualizar_qwen_worker, daemon=True).start()
        return {"ok": True, "progreso": estado_actual.qwen_progreso}

    @app.get("/api/sistema/actualizacion", dependencies=[Depends(verificar_token)])
    async def api_sistema_actualizacion(forzar: bool = False) -> dict[str, object]:
        if estado_actual.actualizacion_cache is None or forzar:
            estado_actual.actualizacion_cache = await to_thread.run_sync(
                consultar_actualizacion_github, __version__
            )
        return {
            **estado_actual.actualizacion_cache,
            "qwen_actualizacion": estado_version_qwen(estado_actual.qwen_dir),
        }

    @app.post("/api/sistema/abrir-descarga", dependencies=[Depends(verificar_token)])
    async def api_abrir_descarga(body: dict[str, str] | None = None) -> dict[str, object]:
        url = (body or {}).get("url") or (
            str(estado_actual.actualizacion_cache.get("url") or "")
            if estado_actual.actualizacion_cache
            else ""
        )
        if not es_url_release_valida(url):
            url = GITHUB_RELEASES_WEB
        webbrowser.open(url)
        return {"ok": True, "url": url}

    @app.post("/api/sistema/abrir-vbcable", dependencies=[Depends(verificar_token)])
    async def api_abrir_vbcable() -> dict[str, object]:
        webbrowser.open(URL_DESCARGA_VBCABLE)
        return {"ok": True, "url": URL_DESCARGA_VBCABLE}

    def _ejecutar_paso_whisper(
        cmd: list[str],
        pct_inicio: int,
        pct_fin: int,
        msg: str,
        duracion_est_s: float = 15.0,
    ) -> None:
        if estado_actual.whisper_install_cancelada.is_set():
            raise InterruptedError("Instalación cancelada por el usuario.")
        estado_actual.whisper_progreso = {
            "activo": True,
            "porcentaje": pct_inicio,
            "mensaje": msg,
            "error": None,
        }
        proc = subprocess.Popen(
            cmd,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            creationflags=_SUBPROCESS_FLAGS,
        )
        estado_actual.whisper_install_proc = proc
        t0 = time.monotonic()
        try:
            while proc.poll() is None:
                if estado_actual.whisper_install_cancelada.is_set():
                    _matar_arbol_proceso(proc)
                    raise InterruptedError("Instalación cancelada por el usuario.")
                transcurrido = time.monotonic() - t0
                avance = 1.0 - (2.718281828 ** (-transcurrido / max(2.0, duracion_est_s)))
                pct = min(pct_fin - 1, pct_inicio + int((pct_fin - pct_inicio) * avance))
                estado_actual.whisper_progreso = {
                    "activo": True,
                    "porcentaje": pct,
                    "mensaje": msg,
                    "error": None,
                }
                time.sleep(0.35)
            if estado_actual.whisper_install_cancelada.is_set():
                raise InterruptedError("Instalación cancelada por el usuario.")
            if proc.returncode != 0:
                raise subprocess.CalledProcessError(proc.returncode, cmd)
        finally:
            if estado_actual.whisper_install_proc is proc:
                estado_actual.whisper_install_proc = None

    def _instalar_whisper_worker() -> None:
        whisper_dir = estado_actual.whisper_dir
        python_sys = _buscar_python_real()

        def _set_uv(pct: int, msg: str) -> None:
            estado_actual.whisper_progreso = {
                "activo": True,
                "porcentaje": pct,
                "mensaje": msg,
                "error": None,
            }

        uv_exe = None if python_sys else _obtener_uv_exe(
            cancelada=estado_actual.whisper_install_cancelada,
            al_progreso=_set_uv,
        )
        if not python_sys and not uv_exe:
            en = estado_actual.idioma_ui == "en"
            estado_actual.whisper_progreso = {
                "activo": False,
                "porcentaje": 0,
                "mensaje": "",
                "error": (
                    "Python 3.11 was not found and portable uv could not be downloaded."
                    if en
                    else "No se encontró Python 3.11 ni se pudo descargar el gestor portátil uv."
                ),
            }
            return

        marcador = whisper_dir / ".instalando"
        try:
            whisper_dir.mkdir(parents=True, exist_ok=True)
            marcador.write_text("1", encoding="utf-8")

            cmd_venv = (
                [python_sys, "-m", "venv", str(whisper_dir)]
                if python_sys
                else [str(uv_exe), "venv", "--python", "3.11", str(whisper_dir), "--seed"]
            )
            _ejecutar_paso_whisper(
                cmd_venv,
                5,
                22,
                "Creando entorno aislado Python 3.11 (.venv-whisper)...",
                duracion_est_s=10.0 if uv_exe else 6.0,
            )
            py_whisper = str(whisper_dir / "Scripts" / "python.exe")
            pip_whisper = str(whisper_dir / "Scripts" / "pip.exe")

            _ejecutar_paso_whisper(
                [py_whisper, "-m", "pip", "install", "--upgrade", "pip", "-q"],
                22,
                32,
                "Actualizando pip en .venv-whisper...",
                duracion_est_s=6.0,
            )
            _ejecutar_paso_whisper(
                [pip_whisper, "install", "faster-whisper"],
                32,
                68,
                "Instalando faster-whisper (CPU int8)...",
                duracion_est_s=28.0,
            )

            worker_script = ruta_worker_whisper()
            if worker_script.is_file():
                _ejecutar_paso_whisper(
                    [py_whisper, str(worker_script), "--modelo", "small", "--preload-only"],
                    68,
                    99,
                    "Descargando modelo Whisper small (~250 MB)...",
                    duracion_est_s=30.0,
                )

            if marcador.exists():
                marcador.unlink()
            estado_actual.whisper_progreso = {
                "activo": False,
                "porcentaje": 100,
                "mensaje": "Dictado por voz (Whisper) instalado correctamente.",
                "error": None,
            }
        except InterruptedError:
            shutil.rmtree(whisper_dir, ignore_errors=True)
            estado_actual.whisper_progreso = {
                "activo": False,
                "porcentaje": 0,
                "mensaje": "Instalación cancelada y archivos eliminados.",
                "error": None,
            }
        except Exception as exc:  # noqa: BLE001
            shutil.rmtree(whisper_dir, ignore_errors=True)
            estado_actual.whisper_progreso = {
                "activo": False,
                "porcentaje": 0,
                "mensaje": "",
                "error": f"Error al instalar Dictado (Whisper): {exc}",
            }
        finally:
            if marcador.exists():
                try:
                    marcador.unlink()
                except OSError:
                    pass

    @app.get("/api/dictado/estado", dependencies=[Depends(verificar_token)])
    async def api_estado_dictado() -> dict[str, object]:
        return estado_actual.dictado.consumir_estado(estado_actual.whisper_dir)

    @app.post("/api/dictado/iniciar", dependencies=[Depends(verificar_token)])
    async def api_iniciar_dictado(solicitud: SolicitudDictado) -> dict[str, object]:
        try:
            return await to_thread.run_sync(
                estado_actual.dictado.iniciar,
                estado_actual.whisper_dir,
                estado_actual.microfono_id,
                solicitud.idioma,
                estado_actual.mezclador,
                list(estado_actual.diccionario.keys()),
            )
        except RuntimeError as exc:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=str(exc),
            ) from exc

    @app.post("/api/dictado/detener", dependencies=[Depends(verificar_token)])
    async def api_detener_dictado() -> dict[str, object]:
        return await to_thread.run_sync(
            estado_actual.dictado.detener,
            estado_actual.mezclador,
        )

    @app.post("/api/dictado/instalar", dependencies=[Depends(verificar_token)])
    async def api_instalar_dictado() -> dict[str, object]:
        if estado_actual.whisper_progreso.get("activo"):
            return {"ok": True, "progreso": estado_actual.whisper_progreso}
        estado_actual.whisper_install_cancelada.clear()
        estado_actual.whisper_progreso = {
            "activo": True,
            "porcentaje": 5,
            "mensaje": "Iniciando instalación de Dictado (Whisper)...",
            "error": None,
        }
        threading.Thread(target=_instalar_whisper_worker, daemon=True).start()
        return {"ok": True, "progreso": estado_actual.whisper_progreso}

    @app.post("/api/dictado/cancelar-instalacion", dependencies=[Depends(verificar_token)])
    async def api_cancelar_instalacion_dictado() -> dict[str, object]:
        estado_actual.whisper_install_cancelada.set()
        _matar_arbol_proceso(estado_actual.whisper_install_proc)
        estado_actual.whisper_install_proc = None
        if estado_actual.whisper_dir.exists():
            shutil.rmtree(estado_actual.whisper_dir, ignore_errors=True)
        estado_actual.whisper_progreso = {
            "activo": False,
            "porcentaje": 0,
            "mensaje": "Instalación cancelada y archivos eliminados.",
            "error": None,
        }
        return {"ok": True, "progreso": estado_actual.whisper_progreso}

    @app.get("/api/dictado/progreso", dependencies=[Depends(verificar_token)])
    async def api_progreso_dictado() -> dict[str, object]:
        return dict(estado_actual.whisper_progreso)

    @app.post("/api/dictado/desinstalar", dependencies=[Depends(verificar_token)])
    async def api_desinstalar_dictado() -> dict[str, object]:
        estado_actual.dictado.detener(mezclador=estado_actual.mezclador)
        await to_thread.run_sync(cerrar_worker_whisper)
        if estado_actual.whisper_dir.exists():
            try:
                shutil.rmtree(estado_actual.whisper_dir)
            except OSError as exc:
                raise HTTPException(
                    status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                    detail=f"No se pudo borrar {estado_actual.whisper_dir}: {exc}",
                ) from exc
        estado_actual.whisper_progreso = {
            "activo": False,
            "porcentaje": 0,
            "mensaje": "",
            "error": None,
        }
        return {"ok": True}

    return app
