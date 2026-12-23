"""Use the pinned Kaliden inverse and its upstream full-shot receipt."""
import hashlib
import json
import sys
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
from src.tools.assemble_xor import assemble


def package(here):
    source = ROOT / "tmp/latest_candidates/kaliden"
    digest = json.loads((HERE.parent / "exp-f225/results.json").read_text())["archive_sha256"]
    with (source / "submission.zip").open("rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != digest:
            raise ValueError("Kaliden archive changed")
    path = here / "out/invsqrt.kmb"
    with zipfile.ZipFile(source / "submission.zip") as archive:
        path.write_bytes(archive.read("invsqrt.kmb"))
    report = here / "upstream_inverse.json"
    inverse = json.loads((source / "verification.json").read_text())["inverse"]
    report.write_text(json.dumps(inverse, indent=2) + "\n")
    assemble(here.name, here.name, target=37.02816,
             inverse=(path, report, "Kaliden Aiarys exp-f225 inverse"))


if __name__ == "__main__":
    package(HERE)
