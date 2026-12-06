"""Worker aislado para ejecutar inferencia Zero-Shot XTTS-v2 dentro de .venv-xtts."""

from __future__ import annotations

import argparse
import json
import os
import sys

os.environ.setdefault("COQUI_TOS_AGREED", "1")


def _cargar_tts():
    import torch  # noqa: PLC0415

    _orig_torch_load = torch.load

    def _torch_load_compat(*t_args, **t_kwargs):
        t_kwargs.setdefault("weights_only", False)
        return _orig_torch_load(*t_args, **t_kwargs)

    torch.load = _torch_load_compat  # type: ignore[assignment]
    from TTS.api import TTS  # noqa: PLC0415

    dispositivo = "cuda" if torch.cuda.is_available() else "cpu"
    tts = TTS("tts_models/multilingual/multi-dataset/xtts_v2").to(dispositivo)
    return tts


def _servir_persistente() -> int:
    """Mantiene XTTS-v2 cargado en GPU leyendo peticiones JSON por stdin."""
    canal_json = sys.stdout
    sys.stdout = sys.stderr
    tts = _cargar_tts()

    for linea in sys.stdin:
        linea = linea.strip()
        if not linea:
            continue
        try:
            req = json.loads(linea)
            tts.tts_to_file(
                text=str(req["text"]),
                speaker_wav=str(req["speaker_wav"]),
                language=str(req.get("language", "es")),
                file_path=str(req["output"]),
            )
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
