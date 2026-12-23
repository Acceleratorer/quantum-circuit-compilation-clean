"""Match submitted chemistry streams against the exp-f193 counterexamples."""
import hashlib
import json
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def read(exp, name):
    return json.loads((HERE.parent / exp / name).read_text())


def audit(exp, folder):
    receipt = read(exp, "results.json")
    members = read("exp-f175", "package.json")["members"]
    path = ROOT / "tmp/latest_candidates" / folder / "submission.zip"
    with path.open("rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != receipt["archive_sha256"]:
            raise ValueError(exp)
    with zipfile.ZipFile(path) as z:
        if len(set(z.namelist())) != 18 or len(z.namelist()) != 18:
            raise ValueError("unexpected layout")
        for i in range(15):
            name = f"dfthcsos/angle_k_{i}.kmb"
            if hashlib.sha256(z.read(name)).hexdigest() != members[name]["expected_sha256"]:
                raise ValueError(name)
        npz = hashlib.sha256(z.read("dfthcsos/submission.npz")).hexdigest()
    return dict(ref=receipt["submission_ref"], matching_loaders=15, npz_sha256=npz,
                counterexamples=[r["loader"] for r in read("exp-f193", "results.json")
                                 if r["disagreements"]])


if __name__ == "__main__":
    sources = {"exp-f219": "areeb", "exp-f221": "combined_areeb_exp212", "exp-f225": "kaliden"}
    results = {exp: audit(exp, folder) for exp, folder in sources.items()}
    (ROOT / "evals/exp-f226-xor-audit.json").write_text(json.dumps(results, indent=2) + "\n")
