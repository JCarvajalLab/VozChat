"""Dictado por voz offline usando faster-whisper (CPU int8) en subproceso aislado."""

from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import threading
import wave
from pathlib import Path
from typing import Any

import numpy as np

from vozchat.audio.reproductor import _obtener_sd
from vozchat.rutas import carpeta_whisper, ruta_worker_whisper

_SUBPROCESS_FLAGS = getattr(subprocess, "CREATE_NO_WINDOW", 0) if sys.platform == "win32" else 0
_SAMPLE_RATE = 16000
_MIN_DURACION_S = 0.2
_MAX_DURACION_S = 90.0
_PICO_SILENCIO = 0.001
_PICO_NORMALIZAR_MAX = 0.15
_PICO_OBJETIVO = 0.55
_GANANCIA_MAX = 12.0
_UMBRAL_RMS_FUERTE = 0.22
_UMBRAL_PICO_FUERTE = 0.90
_MODELO_DEFECTO = "small"

_WORKER_LOCK = threading.Lock()
_WORKER_PROC: subprocess.Popen[str] | None = None
_WORKER_DIR: Path | None = None


def _python_whisper(whisper_dir: Path) -> Path:
    if sys.platform == "win32":
        return whisper_dir / "Scripts" / "python.exe"
    return whisper_dir / "bin" / "python"


def _site_packages_whisper(whisper_dir: Path) -> Path:
    if sys.platform == "win32":
        return whisper_dir / "Lib" / "site-packages"
    lib_dir = whisper_dir / "lib"
    if lib_dir.exists():
        for hijo in lib_dir.glob("python*/site-packages"):
            return hijo
    return lib_dir / "site-packages"


def dictado_disponible(whisper_dir: Path | None = None) -> bool:
    """Comprueba si .venv-whisper está instalado y listo sin lanzar subprocesos."""
    destino = whisper_dir or carpeta_whisper()
    if (destino / ".instalando").exists():
        return False
    if not _python_whisper(destino).is_file():
        return False
    site_pkg = _site_packages_whisper(destino)
    return (site_pkg / "faster_whisper").is_dir()


def estado_instalacion_dictado(whisper_dir: Path | None = None) -> dict[str, object]:
    """Devuelve resumen de instalación del módulo de dictado."""
    destino = whisper_dir or carpeta_whisper()
    return {
        "disponible": dictado_disponible(destino),
        "ruta_instalacion": str(destino),
        "modelo": _MODELO_DEFECTO,
    }


def transcribir_archivo_audio(
    ruta_audio: Path,
    whisper_dir: Path | None = None,
    idioma: str | None = None,
    vocabulario: list[str] | None = None,
) -> str:
    """Transcribe un archivo de audio (.wav/.mp3) usando el worker local de faster-whisper."""
    destino = whisper_dir or carpeta_whisper()
    if not dictado_disponible(destino):
        raise RuntimeError("El módulo de dictado (Whisper) no está instalado.")
    if not ruta_audio.is_file():
        raise FileNotFoundError(f"No se encontró el archivo de audio: {ruta_audio}")
    idioma_limpio = (
        idioma.strip().lower()
        if isinstance(idioma, str) and idioma.strip().lower() in ("es", "en")
        else None
    )
    return _transcribir_wav_worker(
        destino,
        ruta_audio,
        idioma=idioma_limpio,
        beam_size=2,
        vocabulario=vocabulario,
    )


def cerrar_worker_whisper() -> None:
    """Cierra limpiamente el subproceso persistente de faster-whisper si está abierto."""
    global _WORKER_PROC, _WORKER_DIR
    with _WORKER_LOCK:
        proc = _WORKER_PROC
        _WORKER_PROC = None
        _WORKER_DIR = None
    if proc is None:
        return
    try:
        if proc.poll() is None and proc.stdin is not None:
            proc.stdin.write(json.dumps({"cmd": "shutdown"}) + "\n")
            proc.stdin.flush()
            proc.wait(timeout=3)
    except Exception:  # noqa: BLE001
        pass
    if proc.poll() is None:
        try:
            proc.terminate()
            proc.wait(timeout=2)
        except Exception:  # noqa: BLE001
            try:
                proc.kill()
            except Exception:  # noqa: BLE001
                pass


def _asegurar_worker(whisper_dir: Path) -> subprocess.Popen[str]:
    global _WORKER_PROC, _WORKER_DIR
    with _WORKER_LOCK:
        if _WORKER_PROC is not None and _WORKER_PROC.poll() is None and _WORKER_DIR == whisper_dir:
            return _WORKER_PROC
        py_exe = _python_whisper(whisper_dir)
        worker_script = ruta_worker_whisper()
        if not py_exe.is_file():
            raise RuntimeError("No se encontró el entorno .venv-whisper instalado.")
        if not worker_script.is_file():
            raise RuntimeError("No se encontró el script _whisper_worker.py.")
        env = {**os.environ, "PYTHONUTF8": "1", "PYTHONIOENCODING": "utf-8"}
        proc = subprocess.Popen(
            [str(py_exe), str(worker_script), "--modelo", _MODELO_DEFECTO],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL,
            text=True,
            encoding="utf-8",
            bufsize=1,
            env=env,
            creationflags=_SUBPROCESS_FLAGS,
        )
        _WORKER_PROC = proc
        _WORKER_DIR = whisper_dir
        return proc


def _enviar_comando_worker(whisper_dir: Path, payload: dict[str, object]) -> dict[str, object]:
    proc = _asegurar_worker(whisper_dir)
    with _WORKER_LOCK:
        if proc.stdin is None or proc.stdout is None or proc.poll() is not None:
            raise RuntimeError("El worker de Whisper se detuvo inesperadamente.")
        proc.stdin.write(json.dumps(payload, ensure_ascii=True) + "\n")
        proc.stdin.flush()
        linea = proc.stdout.readline()
    if not linea:
        raise RuntimeError("El worker de Whisper no devolvió respuesta.")
    resp = json.loads(linea)
    if not isinstance(resp, dict):
        raise RuntimeError("Respuesta inválida del worker de Whisper.")
    return resp


def _precalentar_worker(whisper_dir: Path) -> None:
    try:
        _enviar_comando_worker(whisper_dir, {"cmd": "preload", "modelo": _MODELO_DEFECTO})
    except Exception:  # noqa: BLE001
        pass


def _transcribir_wav_worker(
    whisper_dir: Path,
    wav_path: Path,
    idioma: str | None = None,
    beam_size: int = 2,
    vocabulario: list[str] | None = None,
) -> str:
    payload: dict[str, object] = {
        "cmd": "transcribe",
        "wav_path": str(wav_path),
        "language": idioma if idioma in ("es", "en") else None,
        "modelo": _MODELO_DEFECTO,
        "beam_size": max(1, min(5, int(beam_size))),
        "vocabulario": list(vocabulario) if vocabulario else [],
    }
    ultimo_error: Exception | None = None
    for intento in range(2):
        try:
            resp = _enviar_comando_worker(whisper_dir, payload)
            if not resp.get("ok"):
                raise RuntimeError(str(resp.get("error") or "Error desconocido en Whisper."))
            return str(resp.get("texto", "")).strip()
        except Exception as exc:  # noqa: BLE001
            ultimo_error = exc
            if intento == 0:
                cerrar_worker_whisper()
                continue
    raise RuntimeError(str(ultimo_error or "Error desconocido en Whisper."))


def _remuestrear_mono(audio: np.ndarray, orig_hz: int, destino_hz: int) -> np.ndarray:
    """Remuestrea audio mono 1D usando interpolación lineal de NumPy."""
    if orig_hz == destino_hz or orig_hz <= 0 or destino_hz <= 0 or len(audio) == 0:
        return audio
    nuevo_largo = max(1, int(round(len(audio) * (destino_hz / float(orig_hz)))))
    x_orig = np.linspace(0.0, 1.0, num=len(audio), endpoint=False)
    x_nuevo = np.linspace(0.0, 1.0, num=nuevo_largo, endpoint=False)
    return np.interp(x_nuevo, x_orig, audio).astype(np.float32)


def _guardar_wav_mono16(ruta: Path, audio: np.ndarray, frecuencia: int = _SAMPLE_RATE) -> None:
    clip = np.clip(audio, -1.0, 1.0)
    pcm16 = (clip * 32767.0).astype(np.int16)
    with wave.open(str(ruta), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(frecuencia)
        wf.writeframes(pcm16.tobytes())


def _normalizar_para_whisper(audio: np.ndarray) -> np.ndarray:
    """Amplifica suavemente micrófonos bajos para mejorar la detección de voz."""
    if len(audio) == 0:
        return audio
    pico = float(np.max(np.abs(audio)))
    if pico <= _PICO_SILENCIO or pico >= _PICO_NORMALIZAR_MAX:
        return audio
    ganancia = min(_GANANCIA_MAX, _PICO_OBJETIVO / pico)
    return np.clip(audio * ganancia, -1.0, 1.0).astype(np.float32)


def aplicar_enfasis_por_volumen(texto: str, rms: float, pico: float) -> str:
    """Ajusta signos de exclamación de forma conservadora si el usuario habló fuerte."""
    limpio = texto.strip()
    if not limpio:
        return ""
    if rms < _UMBRAL_RMS_FUERTE and pico < _UMBRAL_PICO_FUERTE:
        return limpio
    if limpio.endswith(("?", "!", "¿", "¡")):
        return limpio
    base = limpio[:-1].rstrip() if limpio.endswith(".") else limpio
    if not base:
        return limpio
    if base.startswith("¡"):
        return f"{base}!"
    return f"¡{base}!"


def _consultar_frecuencia_entrada(audio_sd: Any, microfono_id: int | None) -> int:
    try:
        info = audio_sd.query_devices(microfono_id, "input")
        hz = int(float(info.get("default_samplerate", _SAMPLE_RATE)))
        if hz > 0:
            return hz
    except Exception:  # noqa: BLE001
        pass
    return 48000


class GestorDictado:
    """Grabación continua estilo dictado con transcripción completa al detener."""

    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._whisper_dir: Path | None = None
        self._idioma: str | None = None
        self._escuchando = False
        self._procesando = False
        self._nivel = 0.0
        self._error: str | None = None
        self._textos_pendientes: list[str] = []

        self._stream_in: Any | None = None
        self._frecuencia_captura = _SAMPLE_RATE
        self._usando_tap = False
        self._mezclador_ref: Any | None = None
        self._silencio_previo: bool | None = None

        self._bloques_grabacion: list[np.ndarray] = []
        self._muestras_grabadas = 0
        self._texto_parcial = ""
        self._vocabulario: list[str] = []
        self._parar_preview = threading.Event()
        self._hilo_preview: threading.Thread | None = None

    def _bucle_preview(self, whisper_dir: Path) -> None:
        _precalentar_worker(whisper_dir)
        ultimas_muestras = 0
        while not self._parar_preview.wait(1.3):
            with self._lock:
                if not self._escuchando or self._parar_preview.is_set():
                    break
                muestras = self._muestras_grabadas
                hz_captura = self._frecuencia_captura
                idioma = self._idioma
                vocab = list(self._vocabulario)
                min_total = int(hz_captura * 0.5)
                min_nuevo = int(hz_captura * 0.4)
                if muestras < min_total or (muestras - ultimas_muestras) < min_nuevo:
                    continue
                bloques = list(self._bloques_grabacion)
            if not bloques:
                continue
            audio = np.concatenate(bloques, axis=0)
            if hz_captura != _SAMPLE_RATE and hz_captura > 0:
                audio = _remuestrear_mono(audio, hz_captura, _SAMPLE_RATE)
            pico = float(np.max(np.abs(audio))) if len(audio) > 0 else 0.0
            if pico < _PICO_SILENCIO:
                ultimas_muestras = muestras
                continue
            ultimas_muestras = muestras
            audio_prep = _normalizar_para_whisper(audio)
            tmp_path: Path | None = None
            try:
                if self._parar_preview.is_set():
                    break
                with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tf:
                    tmp_path = Path(tf.name)
                _guardar_wav_mono16(tmp_path, audio_prep, _SAMPLE_RATE)
                texto = _transcribir_wav_worker(
                    whisper_dir,
                    tmp_path,
                    idioma=idioma,
                    beam_size=1,
                    vocabulario=vocab,
                )
                if texto:
                    with self._lock:
                        if self._escuchando and not self._parar_preview.is_set():
                            self._texto_parcial = texto
            except Exception:  # noqa: BLE001
                pass
            finally:
                if tmp_path is not None:
                    try:
                        tmp_path.unlink(missing_ok=True)
                    except OSError:
                        pass

    def info_instalacion(self, whisper_dir: Path | None = None) -> dict[str, object]:
        return estado_instalacion_dictado(whisper_dir or self._whisper_dir or carpeta_whisper())

    def _limpiar_buffer_sin_lock(self) -> None:
        self._bloques_grabacion.clear()
        self._muestras_grabadas = 0

    def _recibir_muestras(self, mono: np.ndarray, frecuencia: int = _SAMPLE_RATE) -> None:
        if mono is None or len(mono) == 0:
            return
        datos = np.asarray(mono, dtype=np.float32).reshape(-1)
        if len(datos) == 0:
            return

        rms = float(np.sqrt(np.mean(np.square(datos))))
        pico = float(np.max(np.abs(datos)))
        nivel = min(1.0, max(rms * 4.5, pico * 0.9))

        with self._lock:
            if not self._escuchando:
                self._nivel = 0.0
                return
            self._nivel = nivel
            hz = int(frecuencia) if frecuencia and frecuencia > 0 else self._frecuencia_captura
            if self._frecuencia_captura != hz and self._muestras_grabadas == 0:
                self._frecuencia_captura = hz
            max_muestras = int(self._frecuencia_captura * _MAX_DURACION_S)
            if self._muestras_grabadas >= max_muestras:
                return
            if hz != self._frecuencia_captura and self._frecuencia_captura > 0:
                datos = _remuestrear_mono(datos, hz, self._frecuencia_captura)
            self._bloques_grabacion.append(datos.copy())
            self._muestras_grabadas += len(datos)

    def iniciar(
        self,
        whisper_dir: Path | None = None,
        microfono_id: int | None = None,
        idioma: str = "auto",
        mezclador: Any | None = None,
        vocabulario: list[str] | None = None,
    ) -> dict[str, object]:
        """Inicia la captura continua del micrófono y precalienta el modelo Whisper."""
        destino = whisper_dir or carpeta_whisper()
        if not dictado_disponible(destino):
            raise RuntimeError("El módulo de dictado (Whisper) no está instalado.")

        with self._lock:
            if self._escuchando:
                return self.consumir_estado(destino)
            self._whisper_dir = destino
            idioma_limpio = idioma.strip().lower() if isinstance(idioma, str) else "auto"
            self._idioma = idioma_limpio if idioma_limpio in ("es", "en") else None
            self._vocabulario = [str(v).strip() for v in (vocabulario or []) if str(v).strip()]
            self._error = None
            self._procesando = False
            self._texto_parcial = ""
            self._limpiar_buffer_sin_lock()
            self._frecuencia_captura = _SAMPLE_RATE
            self._parar_preview.clear()
            self._escuchando = True

        # Precalentar y actualizar vista previa en vivo cada ~1.3 s mientras el usuario habla
        self._hilo_preview = threading.Thread(
            target=self._bucle_preview,
            args=(destino,),
            daemon=True,
        )
        self._hilo_preview.start()

        # Reutilizar stream del mezclador si está abierto para evitar conflictos de micrófono
        if mezclador is not None and mezclador.esta_activo():
            self._mezclador_ref = mezclador
            self._silencio_previo = mezclador.esta_silenciado()
            if not self._silencio_previo:
                mezclador.establecer_silencio(True)
            mezclador.establecer_tap_dictado(self._recibir_muestras)
            self._usando_tap = True
            return self.consumir_estado(destino)

        audio_sd = _obtener_sd()
        hz_nativo = _consultar_frecuencia_entrada(audio_sd, microfono_id)
        candidatos_hz: list[int] = []
        for cand in (hz_nativo, 48000, 16000):
            if cand > 0 and cand not in candidatos_hz:
                candidatos_hz.append(cand)

        ultimo_exc: Exception | None = None
        for hz in candidatos_hz:
            try:
                def _cb(indata: np.ndarray, _frames: int, _t: Any, _s: Any, _hz: int = hz) -> None:
                    mono = indata[:, 0] if indata.ndim > 1 else indata
                    self._recibir_muestras(mono, _hz)

                stream = audio_sd.InputStream(
                    samplerate=hz,
                    device=microfono_id,
                    channels=1,
                    dtype="float32",
                    blocksize=1024,
                    callback=_cb,
                )
                stream.start()
                with self._lock:
                    self._frecuencia_captura = hz
                self._stream_in = stream
                self._usando_tap = False
                ultimo_exc = None
                break
            except Exception as exc:  # noqa: BLE001
                ultimo_exc = exc

        if ultimo_exc is not None:
            with self._lock:
                self._escuchando = False
                self._nivel = 0.0
                self._error = f"No se pudo abrir el micrófono para dictar: {ultimo_exc}"
            raise RuntimeError(self._error) from ultimo_exc

        return self.consumir_estado(destino)

    def detener(self, mezclador: Any | None = None) -> dict[str, object]:
        """Cierra la captura, transcribe todo el segmento y devuelve el texto directamente."""
        self._parar_preview.set()
        with self._lock:
            self._escuchando = False
            self._nivel = 0.0
            bloques = list(self._bloques_grabacion)
            hz_captura = self._frecuencia_captura
            whisper_dir = self._whisper_dir or carpeta_whisper()
            idioma = self._idioma
            vocab = list(self._vocabulario)
            self._limpiar_buffer_sin_lock()
            self._texto_parcial = ""
            self._procesando = bool(bloques)

        if self._usando_tap and self._mezclador_ref is not None:
            self._mezclador_ref.establecer_tap_dictado(None)
            if self._silencio_previo is False:
                self._mezclador_ref.establecer_silencio(False)
            self._mezclador_ref = None
            self._silencio_previo = None
            self._usando_tap = False
        elif mezclador is not None and self._silencio_previo is False:
            mezclador.establecer_silencio(False)
            self._silencio_previo = None

        if self._stream_in is not None:
            stream = self._stream_in
            self._stream_in = None
            try:
                stream.stop()
            except Exception:  # noqa: BLE001
                pass
            try:
                stream.close()
            except Exception:  # noqa: BLE001
                pass

        texto_final = ""
        error_msg: str | None = None
        if bloques:
            audio = np.concatenate(bloques, axis=0)
            if hz_captura != _SAMPLE_RATE and hz_captura > 0:
                audio = _remuestrear_mono(audio, hz_captura, _SAMPLE_RATE)
            duracion_s = len(audio) / float(_SAMPLE_RATE)
            pico_orig = float(np.max(np.abs(audio))) if len(audio) > 0 else 0.0
            rms_orig = float(np.sqrt(np.mean(np.square(audio)))) if len(audio) > 0 else 0.0

            if duracion_s >= _MIN_DURACION_S and pico_orig >= _PICO_SILENCIO:
                audio_prep = _normalizar_para_whisper(audio)
                tmp_path: Path | None = None
                try:
                    with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tf:
                        tmp_path = Path(tf.name)
                    _guardar_wav_mono16(tmp_path, audio_prep, _SAMPLE_RATE)
                    texto = _transcribir_wav_worker(
                        whisper_dir,
                        tmp_path,
                        idioma=idioma,
                        beam_size=2,
                        vocabulario=vocab,
                    )
                    if texto:
                        texto_final = aplicar_enfasis_por_volumen(texto, rms_orig, pico_orig)
                except Exception as exc:  # noqa: BLE001
                    error_msg = str(exc)
                finally:
                    if tmp_path is not None:
                        try:
                            tmp_path.unlink(missing_ok=True)
                        except OSError:
                            pass

        with self._lock:
            self._procesando = False
            self._error = error_msg
            self._texto_parcial = ""
            return {
                "disponible": dictado_disponible(whisper_dir),
                "escuchando": False,
                "procesando": False,
                "texto": texto_final,
                "textos": [texto_final] if texto_final else [],
                "texto_parcial": "",
                "nivel": 0.0,
                "error": error_msg,
            }

    def consumir_estado(self, whisper_dir: Path | None = None) -> dict[str, object]:
        """Devuelve el estado actual del dictado drenando cualquier texto pendiente."""
        with self._lock:
            textos = list(self._textos_pendientes)
            self._textos_pendientes.clear()
            error = self._error
            destino = whisper_dir or self._whisper_dir or carpeta_whisper()
            return {
                "disponible": dictado_disponible(destino),
                "escuchando": self._escuchando,
                "procesando": self._procesando,
                "textos": textos,
                "texto_parcial": self._texto_parcial,
                "nivel": round(self._nivel, 3),
                "error": error,
            }
