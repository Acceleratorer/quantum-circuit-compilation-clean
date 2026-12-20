"""Supply edited words and starting weights to exp-216 in memory."""
import io
from pathlib import Path
import sys
import zipfile

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "exp-216"))
from fit import fit


def refit(archive, verifier_dir, edits, output):
    key = "dfthcsos/submission.npz"
    with zipfile.ZipFile(archive) as z:
        p = dict(np.load(io.BytesIO(z.read(key))))
    with np.load(edits) as data:
        p["angle_words"] = data["angle_words"]
        p["W"] = data["W"]
    # Only the starting W enters the projection. Keep the offset shape consistent.
    p["H2_I"] = np.zeros((9,44))
    payload, source = io.BytesIO(), io.BytesIO()
    np.savez(payload, **p)
    with zipfile.ZipFile(source, "w") as z:
        z.writestr(key, payload.getvalue())
    fit(source, verifier_dir, output)


if __name__ == "__main__":
    refit(*sys.argv[1:])
