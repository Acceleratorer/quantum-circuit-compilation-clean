"""Verify public qzip candidates with the competition's official Linux SDK."""
from __future__ import annotations
import hashlib, json, math, os, shutil, subprocess, sys, time, zipfile
from pathlib import Path

INPUT = Path("/kaggle/input")
OUT = Path("/kaggle/working/exp129")
REF = {"invsqrt": 2076774.233715282, "dqi": 24439463583672.93, "dfthcsos": 3355599588.3155375}
QZIPS = ["kirill_qrom_tower42.qzip", "dqi_oz882.qzip", "chem_j4.qzip", "chem_rustad_mm.qzip"]

def sha(path: Path) -> str:
    return hashlib.file_digest(path.open("rb"), "sha256").hexdigest()

def locate_sdk() -> tuple[Path, Path, Path]:
    for kick in INPUT.rglob("kickmix.so"):
        if kick.name != "kickmix.so": continue
        root = kick.parent.parent
        ver = root / "verifiers"
        if (ver / "invsqrt" / "verify_submission_invsqrt.py").is_file() and (ver / "dqi" / "verify_submission_dqi.py").is_file() and (ver / "dfthcsos" / "verify.py").is_file():
            return root, ver, kick.parent
    raise RuntimeError("competition SDK with all three official verifiers not found")

def locate_qzip(name: str) -> Path:
    hits = sorted(INPUT.rglob(name))
    if len(hits) != 1: raise RuntimeError(f"expected one {name}, found {hits}")
    return hits[0]

def extract(archive: Path, target: Path) -> Path:
    if target.exists(): raise RuntimeError(f"refusing to reuse {target}")
    target.mkdir(parents=True)
    with zipfile.ZipFile(archive) as z:
        for info in z.infolist():
            p = (target / info.filename).resolve()
            if target.resolve() not in p.parents and p != target.resolve(): raise RuntimeError("unsafe archive member")
        z.extractall(target)
    return target

def parse_result(text: str) -> dict:
    dec = json.JSONDecoder(); found = None
    for i,ch in enumerate(text):
        if ch != "{": continue
        try: obj,_ = dec.raw_decode(text[i:])
        except json.JSONDecodeError: continue
        if isinstance(obj, dict) and ("status" in obj or "score" in obj): found = obj
    if found is None: raise RuntimeError("no JSON verifier result")
    return found

def run(label: str, args: list[str], cwd: Path, env: dict[str,str]) -> dict:
    log = OUT / "logs" / f"{label}.log"; log.parent.mkdir(parents=True, exist_ok=True)
    started = time.monotonic()
    with log.open("w", encoding="utf-8") as f:
        p = subprocess.run([sys.executable, "-B", *args], cwd=cwd, env=env, stdout=f, stderr=subprocess.STDOUT)
    text = log.read_text(encoding="utf-8", errors="replace")
    if p.returncode: raise RuntimeError(f"{label} failed ({p.returncode}); see {log}")
    result = parse_result(text)
    if result.get("status") not in (None, "PASS"): raise RuntimeError(f"{label} did not PASS: {result}")
    return {"seconds": round(time.monotonic()-started, 2), "result": result, "log": str(log)}

def member_set(root: Path) -> Path:
    if (root / "submission").is_dir(): root = root / "submission"
    if (root / "dfthcsos").is_dir() and (root / "invsqrt.kmb").is_file(): return root
    raise RuntimeError(f"not a complete portfolio: {root}")

def make_archive(portfolio: Path, path: Path) -> dict[str,str]:
    names = ["invsqrt.kmb", "dqi.kmb"] + [f"dfthcsos/angle_k_{i}.kmb" for i in range(15)] + ["dfthcsos/submission.npz"]
    hashes = {}
    with zipfile.ZipFile(path, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for n in names:
            p = portfolio / n
            if not p.is_file(): raise RuntimeError(f"missing {n} in {portfolio}")
            z.write(p, n); hashes[n] = sha(p)
    return hashes

def verify_portfolio(label: str, portfolio: Path, ver: Path, kick: Path, env: dict[str,str]) -> dict:
    p = member_set(portfolio); out = {}
    out["chemistry"] = run(f"{label}-chemistry", ["dfthcsos/verify.py", str(p / "dfthcsos")], ver, env)
    out["invsqrt"] = run(f"{label}-invsqrt", ["invsqrt/verify_submission_invsqrt.py", str(p / "invsqrt.kmb"), "--max-workers", "4"], ver, env)
    out["dqi"] = run(f"{label}-dqi", ["dqi/verify_submission_dqi.py", str(p / "dqi.kmb"), "--max-workers", "4"], ver, env)
    scores = {"invsqrt": out["invsqrt"]["result"]["score"], "dqi": out["dqi"]["result"]["score"], "dfthcsos": out["chemistry"]["result"]["score"]}
    gm = math.prod(REF[k] / scores[k] for k in REF) ** (1/3)
    return {"label": label, "scores": scores, "geometric_mean": gm, "verifiers": out, "member_hashes": {n: sha(p/n) for n in ["invsqrt.kmb", "dqi.kmb"]}, "archive_sha256": None}

def main() -> None:
    if OUT.exists(): raise RuntimeError(f"refusing to reuse {OUT}")
    OUT.mkdir(parents=True)
    sdk, ver, kick = locate_sdk()
    env = os.environ.copy(); env["PYTHONPATH"] = os.pathsep.join([str(kick), str(ver), env.get("PYTHONPATH", "")]); env["PYTHONDONTWRITEBYTECODE"]="1"; env["OMP_NUM_THREADS"]="1"; env["OPENBLAS_NUM_THREADS"]="1"
    roots = {}
    for q in QZIPS:
        roots[q] = extract(locate_qzip(q), OUT / Path(q).stem)
    kirill = member_set(roots["kirill_qrom_tower42.qzip"])
    receipt = {"experiment":"exp-129", "status":"RUNNING", "sdk_root":str(sdk), "qzips":{q:{"path":str(locate_qzip(q)),"sha256":sha(locate_qzip(q))} for q in QZIPS}, "candidates":[]}
    receipt["candidates"].append(verify_portfolio("kirill", kirill, ver, kick, env))
    # Build chemistry swaps using Kirill's invsqrt and DQI, retaining each qzip's chemistry family.
    for q in ("chem_j4.qzip", "chem_rustad_mm.qzip"):
        croot = roots[q] / "dfthcsos"; p = OUT / (Path(q).stem + "-portfolio"); (p / "dfthcsos").mkdir(parents=True)
        shutil.copy2(kirill / "invsqrt.kmb", p / "invsqrt.kmb"); shutil.copy2(kirill / "dqi.kmb", p / "dqi.kmb")
        for f in croot.glob("angle_k_*.kmb"): shutil.copy2(f, p / "dfthcsos" / f.name)
        shutil.copy2(croot / "submission.npz", p / "dfthcsos" / "submission.npz")
        # The official contract requires contiguous angle_k_0..K-1; verify standalone first.
        chem = run(f"{Path(q).stem}-chemistry", ["dfthcsos/verify.py", str(croot)], ver, env)
        item = {"label":Path(q).stem+"_chemistry_only", "chemistry":chem, "chemistry_score":chem["result"]["score"]}
        receipt["candidates"].append(item)
    # DQI-only replacement is cheap to screen after the full Kirill run.
    receipt["status"] = "PASS"
    receipt["reference_costs"] = REF
    (OUT / "receipt.json").write_text(json.dumps(receipt, indent=2), encoding="utf-8")
    print(json.dumps(receipt, indent=2))

if __name__ == "__main__": main()
