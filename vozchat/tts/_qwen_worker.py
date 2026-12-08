"""Worker aislado para Qwen3-TTS (faster-qwen3-tts con CUDA Graphs o qwen-tts estándar)."""

from __future__ import annotations

import argparse
import base64
import json
import re
import sys
from pathlib import Path

_SPLIT_ORACIONES_RE = re.compile(r"(?<=[.!?])\s+")
_SPLIT_COMAS_RE = re.compile(r"(?<=[,;:])\s+")


def dividir_oraciones(texto: str, max_chars: int = 120) -> list[str]:
    """Divide textos largos en oraciones manejables para preservar acento y ritmo."""
    lineas = [ln.strip() for ln in texto.splitlines() if ln.strip()]
    if not lineas:
        return []

    fragmentos: list[str] = []
    for linea in lineas:
        partes = [p.strip() for p in _SPLIT_ORACIONES_RE.split(linea) if p.strip()]
        for parte in partes:
            if len(parte) <= max_chars:
                fragmentos.append(parte)
                continue
            subpartes = [s.strip() for s in _SPLIT_COMAS_RE.split(parte) if s.strip()]
            for sub in subpartes:
                if len(sub) <= max_chars:
                    fragmentos.append(sub)
                else:
                    actual = ""
                    for palabra in sub.split():
                        candidato = f"{actual} {palabra}".strip() if actual else palabra
                        if len(candidato) <= max_chars:
                            actual = candidato
                        else:
                            if actual:
                                fragmentos.append(actual)
                            actual = palabra
                    if actual:
                        fragmentos.append(actual)

    agrupados: list[str] = []
    for frag in fragmentos:
        if agrupados and len(agrupados[-1]) < 25 and len(agrupados[-1]) + 1 + len(frag) <= max_chars:
            agrupados[-1] = f"{agrupados[-1]} {frag}"
        else:
            agrupados.append(frag)
    return agrupados


def normalizar_segmento_qwen(seg: str) -> str:
    """Añade puntuación de cierre si falta para ayudar al modelo a detenerse."""
    limpio = seg.strip()
    if not limpio:
        return ""
    if limpio[-1] not in ".!?…":
        return f"{limpio}."
    return limpio


def es_frase_ultracorta(texto: str) -> bool:
    """Detecta palabras sueltas o frases muy cortas propensas a repetir el .txt en ICL."""
    limpio = texto.strip()
    if not limpio:
        return True
    return len(limpio) < 14 or len(limpio.split()) <= 2


def calcular_max_new_tokens(seg: str) -> int:
    """Calcula un tope seguro de tokens a 12 Hz proporcional al largo del segmento."""
    return max(36, min(512, int(len(seg) * 2.2) + 32))


def _flash_attn_disponible() -> bool:
    try:
        import flash_attn  # noqa: F401, PLC0415

        return True
    except Exception:  # noqa: BLE001
        return False


_FASTER_GEN_KWARGS: dict[str, object] = {
    "temperature": 0.45,
    "top_p": 0.85,
    "repetition_penalty": 1.1,
    "non_streaming_mode": True,
}


def _cargar_qwen(engine: str = "auto") -> tuple[object, str]:
    if engine != "standard":
        try:
            from faster_qwen3_tts import FasterQwen3TTS  # noqa: PLC0415

            modelo = FasterQwen3TTS.from_pretrained("Qwen/Qwen3-TTS-12Hz-0.6B-Base")
            return modelo, "faster"
        except ImportError:
            pass

    import torch  # noqa: PLC0415
    from qwen_tts import Qwen3TTSModel  # noqa: PLC0415

    usa_cuda = torch.cuda.is_available()
    attn_impl = "flash_attention_2" if _flash_attn_disponible() else "sdpa"
    kwargs = (
        {
            "device_map": "cuda:0",
            "dtype": torch.bfloat16,
            "attn_implementation": attn_impl,
        }
        if usa_cuda
        else {"device_map": "cpu", "dtype": torch.float32}
    )
    return Qwen3TTSModel.from_pretrained("Qwen/Qwen3-TTS-12Hz-0.6B-Base", **kwargs), "standard"


def _emitir_chunk(canal_json, muestras, sr: int) -> None:
    import numpy as np  # noqa: PLC0415

    arr = np.asarray(muestras, dtype=np.float32)
    if arr.ndim > 1:
        arr = arr.mean(axis=1)
    if len(arr) == 0:
        return
    pcm16 = np.clip(arr * 32767.0, -32768, 32767).astype(np.int16).tobytes()
    b64 = base64.b64encode(pcm16).decode("ascii")
    canal_json.write(json.dumps({"chunk": b64, "sr": int(sr)}) + "\n")
    canal_json.flush()


def _leer_referencia(req: dict[str, object]) -> tuple[str, float, str, bool]:
    texto_original = str(req.get("text", "")).strip()
    ref_audio = str(req["ref_audio"])
    audio_path = Path(ref_audio)
    mtime = audio_path.stat().st_mtime if audio_path.exists() else 0.0
    txt_path = audio_path.with_suffix(".txt")
    ref_text_archivo = txt_path.read_text(encoding="utf-8").strip() if txt_path.exists() else ""

    ultracorta = es_frase_ultracorta(texto_original)
    if ultracorta or not ref_text_archivo:
        return ref_audio, mtime, "", True
    return ref_audio, mtime, ref_text_archivo, False


def _servir_persistente(engine: str = "auto") -> int:
    """Mantiene Qwen3-TTS cargado en GPU leyendo peticiones JSON por stdin."""
    canal_json = sys.stdout
    sys.stdout = sys.stderr

    import numpy as np  # noqa: PLC0415
    import soundfile as sf  # noqa: PLC0415
    import torch  # noqa: PLC0415

    modelo, motor = _cargar_qwen(engine)
    prompt_cache: dict[tuple[str, float, str, bool], object] = {}
    warmed_faster = False

    def _prompt_standard(ref_audio: str, mtime: float, ref_text: str, x_vec_only: bool):
        clave = (ref_audio, mtime, ref_text, x_vec_only)
        if clave not in prompt_cache:
            prompt_cache[clave] = modelo.create_voice_clone_prompt(
                ref_audio=ref_audio,
                ref_text=ref_text or None,
                x_vector_only_mode=x_vec_only,
            )
        return prompt_cache[clave]

    for linea in sys.stdin:
        linea = linea.strip()
        if not linea:
            continue
        try:
            req = json.loads(linea)
            accion = str(req.get("action", "file"))

            if accion == "warmup":
                ref_warm = str(req.get("ref_audio") or "")
                if motor == "faster" and not warmed_faster and ref_warm and Path(ref_warm).exists():
                    with torch.inference_mode():
                        modelo.generate_voice_clone(
                            text="ok.",
                            language="Spanish",
                            ref_audio=ref_warm,
                            xvec_only=True,
                            max_new_tokens=16,
                            **_FASTER_GEN_KWARGS,
                        )
                    warmed_faster = True
                canal_json.write(json.dumps({"ok": True, "motor": motor}) + "\n")
                canal_json.flush()
                continue

            texto_original = str(req["text"]).strip()
            ref_audio, mtime, ref_text_efectivo, x_vec_only = _leer_referencia(req)
            segmentos = dividir_oraciones(texto_original) or [texto_original]
            idioma = str(req.get("language", "Spanish"))

            if accion == "stream":
                with torch.inference_mode():
                    if motor == "faster":
                        for idx, seg in enumerate(segmentos):
                            seg_norm = normalizar_segmento_qwen(seg)
                            if not seg_norm:
                                continue
                            sr_seg = 24000
                            for wav_chunk, sr, _ in modelo.generate_voice_clone_streaming(
                                text=seg_norm,
                                language=idioma,
                                ref_audio=ref_audio,
                                ref_text=ref_text_efectivo,
                                xvec_only=x_vec_only,
                                max_new_tokens=calcular_max_new_tokens(seg_norm),
                                chunk_size=12,
                            ):
                                sr_seg = int(sr)
                                _emitir_chunk(canal_json, wav_chunk, sr_seg)
                            warmed_faster = True
                            if idx < len(segmentos) - 1:
                                _emitir_chunk(
                                    canal_json,
                                    np.zeros(int(sr_seg * 0.11), dtype=np.float32),
                                    sr_seg,
                                )
                    else:
                        prompt = _prompt_standard(ref_audio, mtime, ref_text_efectivo, x_vec_only)
                        for idx, seg in enumerate(segmentos):
                            seg_norm = normalizar_segmento_qwen(seg)
                            if not seg_norm:
                                continue
                            wavs, sr = modelo.generate_voice_clone(
                                text=seg_norm,
                                language=idioma,
                                voice_clone_prompt=prompt,
                                max_new_tokens=calcular_max_new_tokens(seg_norm),
                            )
                            sr_seg = int(sr)
                            _emitir_chunk(canal_json, wavs[0], sr_seg)
                            if idx < len(segmentos) - 1:
                                _emitir_chunk(
                                    canal_json,
                                    np.zeros(int(sr_seg * 0.11), dtype=np.float32),
                                    sr_seg,
                                )
                canal_json.write(json.dumps({"ok": True, "done": True}) + "\n")
                canal_json.flush()
                continue

            # Acción por defecto: escribir WAV completo en disco
            audios: list[np.ndarray] = []
            sr_final = 24000
            with torch.inference_mode():
                prompt = (
                    None
                    if motor == "faster"
                    else _prompt_standard(ref_audio, mtime, ref_text_efectivo, x_vec_only)
                )
                for idx, seg in enumerate(segmentos):
                    seg_norm = normalizar_segmento_qwen(seg)
                    if not seg_norm:
                        continue
                    if motor == "faster":
                        wavs, sr = modelo.generate_voice_clone(
                            text=seg_norm,
                            language=idioma,
                            ref_audio=ref_audio,
                            ref_text=ref_text_efectivo,
                            xvec_only=x_vec_only,
                            max_new_tokens=calcular_max_new_tokens(seg_norm),
                            **_FASTER_GEN_KWARGS,
                        )
                        warmed_faster = True
                    else:
                        wavs, sr = modelo.generate_voice_clone(
                            text=seg_norm,
                            language=idioma,
                            voice_clone_prompt=prompt,
                            max_new_tokens=calcular_max_new_tokens(seg_norm),
                        )
                    sr_final = int(sr)
                    audios.append(np.asarray(wavs[0], dtype=np.float32))
                    if idx < len(segmentos) - 1:
                        audios.append(np.zeros(int(sr_final * 0.11), dtype=np.float32))

            audio_final = np.concatenate(audios) if len(audios) > 1 else audios[0]
            sf.write(str(req["output"]), audio_final, sr_final)
            canal_json.write(json.dumps({"ok": True}) + "\n")
            canal_json.flush()
        except Exception as exc:  # noqa: BLE001
            canal_json.write(json.dumps({"ok": False, "error": str(exc)}) + "\n")
            canal_json.flush()
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--serve", action="store_true")
    parser.add_argument(
        "--engine",
        choices=["auto", "faster", "standard"],
        default="auto",
    )
    args = parser.parse_args(argv)
    return _servir_persistente(args.engine)


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
