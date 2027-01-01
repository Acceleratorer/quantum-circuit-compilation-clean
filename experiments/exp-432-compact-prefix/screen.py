"""Count adjacent common-control reductions in V7 non-DQI circuits."""
import hashlib
import io
import json
import sys
import zipfile
from pathlib import Path

from compact import km, OUT
from linear_runs import optimize


def main(archive):
    digest = hashlib.sha256(archive.read_bytes()).hexdigest()
    if digest != "a1ba8d81aa00652fb32acf620ca540233a304c86ec7a5c9dc4791fbc7236cf6b":
        raise ValueError("V7 archive mismatch")
    result = dict(archive_sha256=digest, members={})
    with zipfile.ZipFile(archive) as z:
        for name in sorted(z.namelist()):
            if name == "dqi.kmb" or not name.endswith(".kmb"):
                continue
            c = km.Circuit.from_file(io.BytesIO(z.read(name)), format="kmb")
            text = str(c)
            reduced, blocks, saved = optimize(text)
            before = int(c.operation_statistics().num_toffoli_like)
            if saved:
                after = km.Circuit(reduced)
                assert before - int(after.operation_statistics().num_toffoli_like) == saved
            result["members"][name] = dict(static=before, blocks=blocks, saved=saved)
    print({k:v for k,v in result["members"].items() if v["saved"]})
    (OUT / "v7-screen.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf8")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
