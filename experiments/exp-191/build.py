"""Rebuild exp-191 from public archives and Kozy's literal notebook checkpoint.

Requires NumPy. See README.md for source URLs and official verifier commands.
"""

import argparse
import ast
import base64
import hashlib
import io
import json
import lzma
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

import numpy as np


def sha(data):
    return hashlib.sha256(data).hexdigest()


def literal(cell, name):
    tree = ast.parse("".join(cell["source"]))
    return next(
        ast.literal_eval(node.value)
        for node in tree.body
        if isinstance(node, ast.Assign)
        and any(isinstance(target, ast.Name) and target.id == name for target in node.targets)
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for flag in ("notebook", "bundle", "base", "avazaku", "output"):
        parser.add_argument(f"--{flag}", type=Path, required=True)
    args = parser.parse_args()

    cells = json.loads(args.notebook.read_text(encoding="utf-8"))["cells"]
    d = literal(cells[1], "D")
    packed = literal(cells[5], "packed")
    checkpoint = lzma.decompress(base64.b85decode(packed))
    assert sha(checkpoint) == "d13722338b62a37171918da8306307d87e3156c6a6e797745168db7d3c321f69"
    y = np.load(io.BytesIO(checkpoint), allow_pickle=False)
    assert y.shape == (9, 128, 45) and np.isfinite(y).all()

    with ZipFile(args.bundle) as bundle:
        original_table = bundle.read("dfthcsos/submission.npz")
    assert sha(original_table) == d["npz_sha"]
    with np.load(io.BytesIO(original_table), allow_pickle=False) as loaded:
        arrays = {key: loaded[key] for key in loaded.files}
    for key, (encoded, dtype, shape) in d["tab"]["xor"].items():
        arr = np.ascontiguousarray(arrays[key])
        assert str(arr.dtype) == dtype and list(arr.shape) == shape
        raw = np.frombuffer(lzma.decompress(base64.b85decode(encoded)), dtype=np.uint8)
        xor = np.ascontiguousarray(raw.reshape(arr.dtype.itemsize, -1).T).reshape(-1)
        arrays[key] = (np.frombuffer(arr.tobytes(), np.uint8) ^ xor).view(arr.dtype).reshape(arr.shape).copy()
    arrays["W"] = y[:, :-1].copy()
    arrays["H2_I"] = y[:, -1].copy()

    table = io.BytesIO()
    np.savez_compressed(table, **arrays)
    with ZipFile(args.base) as base, ZipFile(args.avazaku) as avazaku:
        names = base.namelist()
        assert len(names) == 18 and len(set(names)) == 18
        assert base.testzip() is None and avazaku.testzip() is None
        payload = {name: base.read(name) for name in names}
        with np.load(io.BytesIO(payload["dfthcsos/submission.npz"]), allow_pickle=False) as baseline:
            assert all(np.array_equal(arrays[key], baseline[key]) for key in arrays if key not in ("W", "H2_I"))
        payload["invsqrt.kmb"] = avazaku.read("invsqrt.kmb")
        payload["dfthcsos/submission.npz"] = table.getvalue()
    assert sha(payload["invsqrt.kmb"]).startswith("339c2325")
    assert sha(payload["dqi.kmb"]).startswith("e671ea68")

    args.output.parent.mkdir(parents=True, exist_ok=True)
    with ZipFile(args.output, "w", compression=ZIP_DEFLATED, compresslevel=6) as out:
        for name in names:
            out.writestr(name, payload[name])
    with ZipFile(args.output) as out:
        assert out.namelist() == names and out.testzip() is None
    print(json.dumps({"sha256": sha(args.output.read_bytes()), "members": len(names), "zip_crc": "PASS"}))


if __name__ == "__main__":
    main()
