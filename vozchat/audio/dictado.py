"""Dictado por voz offline usando faster-whisper (CPU int8) en subproceso aislado."""

from __future__ import annotations

import json
import queue
import subprocess
import sys
import tempfile
import threading
import wave
from pathlib import Path
from typing import Any

import numpy as np

from vozchat.audio.reproductor import _obtener_sd, _remuestrear
from vozchat.rutas import carpeta_whisper, ruta_worker_whisper

_SUBPROCESS_FLAGS = getattr(subprocess, "CREATE_NO_WINDOW", 0) if sys.platform == "win32" else 0
_SAMPLE_RATE = 16000
_BLOCKSIZE = 512
_UMBRAL_VOZ = 0.015
_PAUSA_SILENCIO_S = 0.9
_MIN_HABLA_S = 0.35
_MAX_SEGMENTO_S = 15.0
_PRE_BUFFER_BLOQUES = 6
_UMBRAL_RMS_FUERTE = 0.18
_UMBRAL_PICO_FUERTE = 0.85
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
        proc = subprocess.Popen(
            [str(py_exe), str(worker_script), "--modelo", _MODELO_DEFECTO],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL,
            text=True,
            encoding="utf-8",
            bufsize=1,
            creationflags=_SUBPROCESS_FLAGS,
        )
        _WORKER_PROC = proc
        _WORKER_DIR = whisper_dir
        return proc


def _transcribir_wav_worker(
    whisper_dir: Path,
    wav_path: Path,
    idioma: str | None = None,
) -> str:
    proc = _asegurar_worker(whisper_dir)
    payload: dict[str, object] = {
        "cmd": "transcribe",
        "wav_path": str(wav_path),
        "language": idioma if idioma in ("es", "en") else None,
        "modelo": _MODELO_DEFECTO,
    }
    with _WORKER_LOCK:
        if proc.stdin is None or proc.stdout is None or proc.poll() is not None:
            raise RuntimeError("El worker de Whisper se detuvo inesperadamente.")
        proc.stdin.write(json.dumps(payload, ensure_ascii=False) + "\n")
        proc.stdin.flush()
        linea = proc.stdout.readline()
    if not linea:
        raise RuntimeError("El worker de Whisper no devolvió respuesta.")
    resp = json.loads(linea)
    if not resp.get("ok"):
        raise RuntimeError(str(resp.get("error") or "Error desconocido en Whisper."))
    return str(resp.get("texto", "")).strip()


def _guardar_wav_mono16(ruta: Path, audio: np.ndarray, frecuencia: int = _SAMPLE_RATE) -> None:
    clip = np.clip(audio, -1.0, 1.0)
    pcm16 = (clip * 32767.0).astype(np.int16)
    with wave.open(str(ruta), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(frecuencia)
        wf.writeframes(pcm16.tobytes())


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


class GestorDictado:
    """Controla captura de micrófono, segmentación por pausas (VAD) y transcripción."""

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
        self._usando_tap = False
        self._mezclador_ref: Any | None = None
        self._silencio_previo: bool | None = None

        self._pre_buffer: list[np.ndarray] = []
        self._segmento_actual: list[np.ndarray] = []
        self._en_habla = False
        self._muestras_habla = 0
        self._muestras_silencio = 0
        self._muestras_total = 0

        self._cola_segmentos: queue.Queue[np.ndarray | None] = queue.Queue(maxsize=12)
        self._hilo_worker: threading.Thread | None = None

    def info_instalacion(self, whisper_dir: Path | None = None) -> dict[str, object]:
        return estado_instalacion_dictado(whisper_dir or self._whisper_dir or carpeta_whisper())

    def _reiniciar_buffers(self) -> None:
        self._pre_buffer.clear()
        self._segmento_actual.clear()
        self._en_habla = False
        self._muestras_habla = 0
        self._muestras_silencio = 0
        self._muestras_total = 0

    def _encolar_segmento(self, audio: np.ndarray) -> None:
        if len(audio) < int(_SAMPLE_RATE * _MIN_HABLA_S):
            return
        try:
            self._cola_segmentos.put_nowait(audio)
        except queue.Full:
            pass

    def _procesar_muestras(self, mono: np.ndarray, frecuencia: int = _SAMPLE_RATE) -> None:
        if mono is None or len(mono) == 0:
            return
        datos = np.asarray(mono, dtype=np.float32).reshape(-1)
        if frecuencia != _SAMPLE_RATE and frecuencia > 0:
            datos = np.asarray(_remuestrear(datos, frecuencia, _SAMPLE_RATE), dtype=np.float32).reshape(-1)
        if len(datos) == 0:
            return

        rms = float(np.sqrt(np.mean(np.square(datos))))
        pico = float(np.max(np.abs(datos)))
        nivel = min(1.0, max(rms * 4.5, pico * 0.9))

        segmento_cerrado: np.ndarray | None = None
        with self._lock:
            if not self._escuchando:
                self._nivel = 0.0
                return
            self._nivel = nivel
            hay_voz = rms >= _UMBRAL_VOZ

            if not self._en_habla:
                self._pre_buffer.append(datos.copy())
                if len(self._pre_buffer) > _PRE_BUFFER_BLOQUES:
                    self._pre_buffer.pop(0)
                if hay_voz:
                    self._en_habla = True
                    self._segmento_actual = list(self._pre_buffer)
                    self._pre_buffer.clear()
                    self._muestras_habla = len(datos)
                    self._muestras_silencio = 0
                    self._muestras_total = sum(len(b) for b in self._segmento_actual)
            else:
                self._segmento_actual.append(datos.copy())
                self._muestras_total += len(datos)
                if hay_voz:
                    self._muestras_habla += len(datos)
                    self._muestras_silencio = 0
                else:
                    self._muestras_silencio += len(datos)

                pausa_alcanzada = self._muestras_silencio >= int(_SAMPLE_RATE * _PAUSA_SILENCIO_S)
                max_alcanzado = self._muestras_total >= int(_SAMPLE_RATE * _MAX_SEGMENTO_S)
                if pausa_alcanzada or max_alcanzado:
                    if self._muestras_habla >= int(_SAMPLE_RATE * _MIN_HABLA_S) and self._segmento_actual:
                        segmento_cerrado = np.concatenate(self._segmento_actual, axis=0)
                    self._reiniciar_buffers()

        if segmento_cerrado is not None:
            self._encolar_segmento(segmento_cerrado)

    def _bucle_transcripcion(self) -> None:
        while True:
            segmento = self._cola_segmentos.get()
            if segmento is None:
                break
            with self._lock:
                self._procesando = True
                whisper_dir = self._whisper_dir or carpeta_whisper()
                idioma = self._idioma
            tmp_path: Path | None = None
            try:
                with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tf:
                    tmp_path = Path(tf.name)
                _guardar_wav_mono16(tmp_path, segmento, _SAMPLE_RATE)
                texto = _transcribir_wav_worker(whisper_dir, tmp_path, idioma=idioma)
                if texto:
                    rms = float(np.sqrt(np.mean(np.square(segmento))))
                    pico = float(np.max(np.abs(segmento)))
                    texto_final = aplicar_enfasis_por_volumen(texto, rms, pico)
                    with self._lock:
                        self._textos_pendientes.append(texto_final)
                        self._error = None
            except Exception as exc:  # noqa: BLE001
                with self._lock:
                    self._error = str(exc)
            finally:
                if tmp_path is not None:
                    try:
                        tmp_path.unlink(missing_ok=True)
                    except OSError:
                        pass
                with self._lock:
                    self._procesando = not self._cola_segmentos.empty()

    def iniciar(
        self,
        whisper_dir: Path | None = None,
        microfono_id: int | None = None,
        idioma: str = "auto",
        mezclador: Any | None = None,
    ) -> dict[str, object]:
        """Inicia la escucha del micrófono y transcripción por pausas."""
        destino = whisper_dir or carpeta_whisper()
        if not dictado_disponible(destino):
            raise RuntimeError("El módulo de dictado (Whisper) no está instalado.")

        with self._lock:
            if self._escuchando:
                return self.consumir_estado()
            self._whisper_dir = destino
            idioma_limpio = idioma.strip().lower() if isinstance(idioma, str) else "auto"
            self._idioma = idioma_limpio if idioma_limpio in ("es", "en") else None
            self._error = None
            self._reiniciar_buffers()
            self._escuchando = True

        # Evitar doble voz en Discord si el mezclador está activo y sin silenciar
        if mezclador is not None and mezclador.esta_activo():
            self._mezclador_ref = mezclador
            self._silencio_previo = mezclador.esta_silenciado()
            if not self._silencio_previo:
                mezclador.establecer_silencio(True)
            mezclador.establecer_tap_dictado(self._procesar_muestras)
            self._usando_tap = True
        else:
            try:
                audio_sd = _obtener_sd()

                def _cb(indata: np.ndarray, _frames: int, _t: Any, _s: Any) -> None:
                    mono = indata[:, 0] if indata.ndim > 1 else indata
                    self._procesar_muestras(mono, _SAMPLE_RATE)

                stream = audio_sd.InputStream(
                    samplerate=_SAMPLE_RATE,
                    device=microfono_id,
                    channels=1,
                    dtype="float32",
                    blocksize=_BLOCKSIZE,
                    callback=_cb,
                )
                stream.start()
                self._stream_in = stream
                self._usando_tap = False
            except Exception as exc:  # noqa: BLE001
                with self._lock:
                    self._escuchando = False
                    self._nivel = 0.0
                    self._error = f"No se pudo abrir el micrófono para dictar: {exc}"
                raise RuntimeError(self._error) from exc

        if self._hilo_worker is None or not self._hilo_worker.is_alive():
            self._hilo_worker = threading.Thread(target=self._bucle_transcripcion, daemon=True)
            self._hilo_worker.start()

        return self.consumir_estado()

    def detener(self, mezclador: Any | None = None) -> dict[str, object]:
        """Detiene la escucha, encola el último tramo hablado y restaura el mezclador."""
        segmento_final: np.ndarray | None = None
        with self._lock:
            estaba_escuchando = self._escuchando
            self._escuchando = False
            self._nivel = 0.0
            if estaba_escuchando and self._muestras_habla >= int(_SAMPLE_RATE * _MIN_HABLA_S) and self._segmento_actual:
                segmento_final = np.concatenate(self._segmento_actual, axis=0)
            self._reiniciar_buffers()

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

        if segmento_final is not None:
            self._encolar_segmento(segmento_final)

        return self.consumir_estado()

    def consumir_estado(self, whisper_dir: Path | None = None) -> dict[str, object]:
        """Devuelve el estado actual del dictado drenando los textos transcritos."""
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
                "nivel": round(self._nivel, 3),
                "error": error,
            }
