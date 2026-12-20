"""Build exp-208 from the verified KozyKappa and Areeb notebook outputs."""

import hashlib
import json
import shutil
import sys
import zipfile
from pathlib import Path

BASE = "e2bb97cfcc023db83d5d2ca4b89eec9164c86723377a88fc112eec4ec3e20b14"
INV = "25090d7b9d851fea509636d12b3aa514a6856923ec01f1d42b2f7fe68f9376d2"


def digest(stream):
    return hashlib.file_digest(stream, "sha256").hexdigest()


def build(base, donor, dest):
    with base.open("rb") as stream:
        assert digest(stream) == BASE
    for label in ("full", "alternate-full"):
        receipt = json.loads((donor / f"invsqrt-{label}.json").read_text())
        assert receipt["status"] == "PASS" and receipt["verified_shots"] == 200540928
        assert receipt["circuit_sha256"] == INV and receipt["score"] < 60050
    dest.parent.mkdir(exist_ok=True, parents=True)
    with zipfile.ZipFile(base) as src, zipfile.ZipFile(donor / "submission.zip") as other:
        inv = other.read("invsqrt.kmb")
        assert hashlib.sha256(inv).hexdigest() == INV
        assert len(src.namelist()) == len(set(src.namelist())) == 18
        with zipfile.ZipFile(dest, "x", zipfile.ZIP_DEFLATED, compresslevel=1) as out:
            for name in src.namelist():
                info = zipfile.ZipInfo(name)
                info.compress_type = zipfile.ZIP_DEFLATED
                if name == "invsqrt.kmb":
                    out.writestr(info, inv)
                else:
                    with src.open(name) as inp, out.open(info, "w", force_zip64=True) as dst:
                        shutil.copyfileobj(inp, dst, 8 << 20)
        with zipfile.ZipFile(dest) as result:
            assert result.namelist() == src.namelist() and result.testzip() is None
            for name in result.namelist():
                with src.open(name) as old, result.open(name) as new:
                    assert digest(new) == (INV if name == "invsqrt.kmb" else digest(old))
    with dest.open("rb") as stream:
        print(digest(stream), dest.stat().st_size, "18 members CRC and SHA-256 PASS")


if __name__ == "__main__":
    build(*map(Path, sys.argv[1:]))
