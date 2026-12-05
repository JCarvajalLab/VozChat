"""Worker aislado para ejecutar inferencia RVC dentro de .venv-rvc."""

from __future__ import annotations

import argparse
import json
import sys


def _cargar_rvc(torch_mod):
    _orig_torch_load = torch_mod.load

    def _torch_load_compat(*t_args, **t_kwargs):
        t_kwargs.setdefault("weights_only", False)
        return _orig_torch_load(*t_args, **t_kwargs)

    torch_mod.load = _torch_load_compat  # type: ignore[assignment]
    from rvc_python.infer import RVCInference  # noqa: PLC0415

    return RVCInference


def _servir_persistente(RVCInference, dispositivo: str) -> int:
    """Mantiene RVC y el modelo cargados en GPU leyendo peticiones JSON por stdin."""
    canal_json = sys.stdout
    sys.stdout = sys.stderr
    infer = RVCInference(device=dispositivo)
    modelo_actual: tuple[str, str] | None = None

    for linea in sys.stdin:
        linea = linea.strip()
        if not linea:
            continue
        try:
            req = json.loads(linea)
            modelo = str(req["model"])
            index = str(req.get("index", ""))
            pitch = max(-12, min(12, int(req.get("pitch", 0))))
            index_rate = max(0.0, min(1.0, float(req.get("index_rate", 0.75))))
            protect = max(0.0, min(0.5, float(req.get("protect", 0.33))))
            f0method = str(req.get("f0method", "rmvpe"))
            if f0method not in {"rmvpe", "pm", "harvest"}:
                f0method = "rmvpe"

            if modelo_actual != (modelo, index):
                infer.load_model(modelo, index_path=index)
                modelo_actual = (modelo, index)

            infer.set_params(
                f0up_key=pitch,
                f0method=f0method,
                index_rate=index_rate,
                protect=protect,
                rms_mix_rate=0.25,
            )
            infer.infer_file(str(req["input"]), str(req["output"]))
            canal_json.write(json.dumps({"ok": True}) + "\n")
            canal_json.flush()
        except Exception as exc:  # noqa: BLE001
            canal_json.write(json.dumps({"ok": False, "error": str(exc)}) + "\n")
            canal_json.flush()
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--check-cuda", action="store_true")
    parser.add_argument("--serve", action="store_true")
    parser.add_argument("--model", default="")
    parser.add_argument("--index", default="")
    parser.add_argument("--pitch", type=int, default=0)
    parser.add_argument("--index-rate", type=float, default=0.75)
    parser.add_argument("--protect", type=float, default=0.33)
    parser.add_argument("--f0method", default="rmvpe")
    parser.add_argument("--input", default="")
    parser.add_argument("--output", default="")
    args = parser.parse_args(argv)

    import torch  # noqa: PLC0415

    if args.check_cuda:
        print("1" if torch.cuda.is_available() else "0")
        return 0

    RVCInference = _cargar_rvc(torch)
    dispositivo = "cuda:0" if torch.cuda.is_available() else "cpu:0"

    if args.serve:
        return _servir_persistente(RVCInference, dispositivo)

    infer = RVCInference(device=dispositivo)
    infer.load_model(args.model, index_path=args.index)
    f0method = args.f0method if args.f0method in {"rmvpe", "pm", "harvest"} else "rmvpe"
    infer.set_params(
        f0up_key=max(-12, min(12, args.pitch)),
        f0method=f0method,
        index_rate=max(0.0, min(1.0, args.index_rate)),
        protect=max(0.0, min(0.5, args.protect)),
        rms_mix_rate=0.25,
    )
    infer.infer_file(args.input, args.output)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
