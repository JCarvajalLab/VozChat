"""Worker aislado para ejecutar inferencia Zero-Shot Qwen3-TTS dentro de .venv-qwen."""

from __future__ import annotations

import argparse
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


def _cargar_qwen():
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
    return Qwen3TTSModel.from_pretrained("Qwen/Qwen3-TTS-12Hz-0.6B-Base", **kwargs)


def _servir_persistente() -> int:
    """Mantiene Qwen3-TTS cargado en GPU leyendo peticiones JSON por stdin."""
    canal_json = sys.stdout
    sys.stdout = sys.stderr

    import numpy as np  # noqa: PLC0415
    import soundfile as sf  # noqa: PLC0415
    import torch  # noqa: PLC0415

    modelo = _cargar_qwen()
    prompt_cache: dict[tuple[str, float, str, bool], object] = {}

    for linea in sys.stdin:
        linea = linea.strip()
        if not linea:
            continue
        try:
            req = json.loads(linea)
            texto_original = str(req["text"]).strip()
            ref_audio = str(req["ref_audio"])
            audio_path = Path(ref_audio)
            mtime = audio_path.stat().st_mtime if audio_path.exists() else 0.0
            txt_path = audio_path.with_suffix(".txt")
            ref_text_archivo = txt_path.read_text(encoding="utf-8").strip() if txt_path.exists() else ""

            ultracorta = es_frase_ultracorta(texto_original)
            if ultracorta or not ref_text_archivo:
                ref_text_efectivo = ""
                x_vec_only = True
            else:
                ref_text_efectivo = ref_text_archivo
                x_vec_only = False

            clave_prompt = (ref_audio, mtime, ref_text_efectivo, x_vec_only)
            if clave_prompt not in prompt_cache:
                prompt_cache[clave_prompt] = modelo.create_voice_clone_prompt(
                    ref_audio=ref_audio,
                    ref_text=ref_text_efectivo or None,
                    x_vector_only_mode=x_vec_only,
                )
            prompt = prompt_cache[clave_prompt]

            segmentos = dividir_oraciones(texto_original) or [texto_original]
            idioma = str(req.get("language", "Spanish"))

            audios: list[np.ndarray] = []
            sr_final = 24000
            with torch.inference_mode():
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
    parser.parse_args(argv)
    return _servir_persistente()


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
