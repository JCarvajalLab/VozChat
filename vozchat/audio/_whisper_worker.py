"""Worker persistente aislado para dictado por voz con faster-whisper (CPU int8)."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

_PROTO_OUT = sys.stdout


def _emitir(payload: dict[str, object]) -> None:
    _PROTO_OUT.write(json.dumps(payload, ensure_ascii=True) + "\n")
    _PROTO_OUT.flush()


def _prompt_puntuacion(idioma: str | None, vocabulario: list[str] | None = None) -> str:
    """Sugiere estilo de puntuación completa y vocabulario gamer/personal."""
    if idioma == "en":
        base = (
            "Hello, how are you? I'm doing well, thanks! "
            "Vocabulary: Discord, gank, bot, mid, top, jungle, push, rush, ult, farm, ward, nerf, buff, gg, afk, brb."
        )
    else:
        base = (
            "Hola, ¿cómo estás? Bien, gracias. ¡Qué bueno! "
            "Vocabulario: Discord, gank, gankeen, bot, mid, top, jungla, push, rushear, ulti, farmear, ward, nerf, buff, gg, afk, brb."
        )
    if not vocabulario:
        return base
    base_lower = base.lower()
    extras: list[str] = []
    vistos: set[str] = set()
    for raw in vocabulario:
        termino = str(raw).strip()
        if not termino or len(termino) > 32:
            continue
        clave = termino.lower()
        if clave in vistos or clave in base_lower:
            continue
        vistos.add(clave)
        extras.append(termino)
        if len(extras) >= 20:
            break
    if not extras:
        return base
    return f"{base[:-1]}, {', '.join(extras)}."


def _cargar_modelo(nombre: str, device: str = "cpu", compute_type: str = "int8"):
    from faster_whisper import WhisperModel

    return WhisperModel(nombre, device=device, compute_type=compute_type)


def main() -> int:
    global _PROTO_OUT
    _PROTO_OUT = sys.stdout
    for stream in (sys.stdin, _PROTO_OUT):
        if hasattr(stream, "reconfigure"):
            try:
                stream.reconfigure(encoding="utf-8")
            except Exception:  # noqa: BLE001
                pass
    sys.stdout = sys.stderr

    parser = argparse.ArgumentParser(description="Worker de dictado faster-whisper para VozChat")
    parser.add_argument("--modelo", default="small")
    parser.add_argument("--device", default="cpu")
    parser.add_argument("--compute-type", default="int8")
    parser.add_argument("--preload-only", action="store_true")
    args = parser.parse_args()

    if args.preload_only:
        try:
            _cargar_modelo(args.modelo, device=args.device, compute_type=args.compute_type)
            _emitir({"ok": True, "modelo": args.modelo})
            return 0
        except Exception as exc:  # noqa: BLE001
            _emitir({"ok": False, "error": str(exc)})
            return 1

    modelo = None
    modelo_nombre = args.modelo

    def asegurar_modelo(nombre_req: str | None = None):
        nonlocal modelo, modelo_nombre
        objetivo = (nombre_req or modelo_nombre or "small").strip()
        if modelo is None or objetivo != modelo_nombre:
            modelo = _cargar_modelo(objetivo, device=args.device, compute_type=args.compute_type)
            modelo_nombre = objetivo
        return modelo

    for linea in sys.stdin:
        linea = linea.strip()
        if not linea:
            continue
        try:
            req = json.loads(linea)
        except json.JSONDecodeError as exc:
            _emitir({"ok": False, "error": f"JSON inválido: {exc}"})
            continue

        cmd = str(req.get("cmd", "")).strip().lower()
        if cmd == "ping":
            _emitir({"ok": True, "modelo_cargado": modelo is not None})
            continue
        if cmd == "shutdown":
            _emitir({"ok": True})
            return 0
        if cmd == "preload":
            try:
                asegurar_modelo(req.get("modelo"))
                _emitir({"ok": True, "modelo": modelo_nombre})
            except Exception as exc:  # noqa: BLE001
                _emitir({"ok": False, "error": str(exc)})
            continue
        if cmd == "transcribe":
            wav_path = str(req.get("wav_path", "")).strip()
            if not wav_path or not Path(wav_path).is_file():
                _emitir({"ok": False, "error": "Archivo de audio temporal no encontrado."})
                continue
            idioma_req = req.get("language")
            idioma = (
                str(idioma_req).strip().lower()
                if isinstance(idioma_req, str) and idioma_req.strip().lower() in ("es", "en")
                else None
            )
            beam_req = req.get("beam_size")
            try:
                beam_size = int(beam_req) if beam_req is not None else 2
            except (TypeError, ValueError):
                beam_size = 2
            beam_size = max(1, min(5, beam_size))
            vocab_req = req.get("vocabulario")
            vocab = vocab_req if isinstance(vocab_req, list) else None
            try:
                inst = asegurar_modelo(req.get("modelo"))
                segmentos, info = inst.transcribe(
                    wav_path,
                    language=idioma,
                    initial_prompt=_prompt_puntuacion(idioma, vocab),
                    vad_filter=True,
                    vad_parameters={"min_silence_duration_ms": 1200, "speech_pad_ms": 400},
                    beam_size=beam_size,
                    condition_on_previous_text=True,
                )
                texto = " ".join(s.text.strip() for s in segmentos if s.text and s.text.strip()).strip()
                idioma_det = getattr(info, "language", None)
                _emitir({"ok": True, "texto": texto, "idioma": idioma_det})
            except Exception as exc:  # noqa: BLE001
                _emitir({"ok": False, "error": str(exc)})
            continue

        _emitir({"ok": False, "error": f"Comando no soportado: {cmd}"})

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
