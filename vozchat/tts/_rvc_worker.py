"""Worker aislado para ejecutar inferencia RVC dentro de .venv-rvc."""

from __future__ import annotations

import argparse
import sys


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--check-cuda", action="store_true")
    parser.add_argument("--model", default="")
    parser.add_argument("--index", default="")
    parser.add_argument("--pitch", type=int, default=0)
    parser.add_argument("--input", default="")
    parser.add_argument("--output", default="")
    args = parser.parse_args(argv)

    import torch  # noqa: PLC0415

    if args.check_cuda:
        print("1" if torch.cuda.is_available() else "0")
        return 0

    _orig_torch_load = torch.load

    def _torch_load_compat(*t_args, **t_kwargs):
        t_kwargs.setdefault("weights_only", False)
        return _orig_torch_load(*t_args, **t_kwargs)

    torch.load = _torch_load_compat  # type: ignore[assignment]

    from rvc_python.infer import RVCInference  # noqa: PLC0415

    dispositivo = "cuda:0" if torch.cuda.is_available() else "cpu:0"
    infer = RVCInference(device=dispositivo)
    infer.load_model(args.model, index_path=args.index)
    infer.set_params(f0up_key=max(-12, min(12, args.pitch)))
    infer.infer_file(args.input, args.output)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
