"""exp-c003: run the unmodified official verifiers on a public submission.zip (Kaggle CPU script).

The archive is pinned by member SHA-256. DQI is checked at the default salt and one more salt.
"""
import glob, hashlib, json, os, subprocess, sys, time, zipfile
from pathlib import Path

OUT, WORK = Path("/kaggle/working"), Path("/tmp/portfolio")
PINS = {
    "invsqrt.kmb": "064a11bfb481ac0cfb3edc58b718b83d3b5194c1b5b1aaff5d2207570f2d6beb",
    "dqi.kmb": "f49a11922191ac96babec2aff5e42f61efa242c877b688cd8ce1cdfeb6e23170",
    "dfthcsos/submission.npz": "c51abff3caf0990fb15321a042ac9dd2abde6b84297b7da042033d7dbe216272",
}


def find(pattern):
    hits = sorted(glob.glob(f"/kaggle/input/**/{pattern}", recursive=True))
    if not hits:
        raise SystemExit(f"missing input {pattern}")
    return hits[0]


def sha(path):
    return hashlib.file_digest(open(path, "rb"), "sha256").hexdigest()


for path in glob.glob("/kaggle/input/**/submission.zip", recursive=True):
    with zipfile.ZipFile(path) as z:
        if set(PINS) <= set(z.namelist()):
            z.extractall(WORK)
            break
else:
    raise SystemExit("pinned submission.zip not found")
got = {name: sha(WORK / name) for name in PINS}
assert got == PINS, got
print("archive", sha(path), flush=True)

vroot = Path(find("dqi/verify_submission_dqi.py")).parent.parent
env = {**os.environ, "PYTHONPATH": f"{vroot}:{Path(find('kickmix/kickmix.so')).parent}"}
inv = next((vroot / "invsqrt").glob("verify*.py"))
jobs = [
    ("dfthcsos", [sys.executable, "-m", "dfthcsos.verify", str(WORK / "dfthcsos")]),
    ("dqi-default", [sys.executable, str(vroot / "dqi/verify_submission_dqi.py"), str(WORK / "dqi.kmb")]),
    ("dqi-salt", [sys.executable, str(vroot / "dqi/verify_submission_dqi.py"), str(WORK / "dqi.kmb"), "--salt", "exp-c003"]),
    ("invsqrt", [sys.executable, str(inv), str(WORK / "invsqrt.kmb")]),
]
results = {}
for name, cmd in jobs:
    t = time.time()
    p = subprocess.run(cmd, env=env, capture_output=True, text=True)
    results[name] = dict(code=p.returncode, seconds=round(time.time() - t), stdout=p.stdout[-3000:], stderr=p.stderr[-1500:])
    print(name, json.dumps(results[name], indent=1), flush=True)
    (OUT / "verify.json").write_text(json.dumps(results, indent=1))
