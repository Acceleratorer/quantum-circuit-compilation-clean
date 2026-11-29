from __future__ import annotations

import argparse
import shutil
from pathlib import Path


HERE = Path(__file__).resolve().parent


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("output_dir", type=Path)
    out = parser.parse_args().output_dir.resolve()
    if out.exists() and any(out.iterdir()):
        raise SystemExit(f"staging directory must be empty: {out}")
    out.mkdir(parents=True, exist_ok=True)
    for name in ("main.py", "kernel-metadata.json"):
        shutil.copyfile(HERE / name, out / name)
    print(out)


if __name__ == "__main__":
    main()
