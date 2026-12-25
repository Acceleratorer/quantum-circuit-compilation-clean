"""Verify one public circuit with the unmodified official verifiers (Kaggle CPU script).

scripts/frontier.py stage fills in CANDIDATE and attaches the notebook that published the circuit.
Writes verify.json and candidate.zip (exactly the verified files) to /kaggle/working. With CANDIDATE["copy"]
it first appends those .kmx lines to the circuit, making an equivalent copy with its own draw.
"""
import glob, hashlib, json, os, shutil, subprocess, sys, time, zipfile
from pathlib import Path

CANDIDATE = {}
OUT, WORK = Path("/kaggle/working"), Path("/tmp/candidate")
SALTS = CANDIDATE.get("salts") or ["", "frontier-a", "frontier-b", "frontier-c"]
NAME = {"invsqrt": "invsqrt.kmb", "dqi": "dqi.kmb", "chemistry": "dfthcsos"}


def digest(stream):
    h = hashlib.sha256()
    for block in iter(lambda: stream.read(1 << 24), b""):
        h.update(block)
    return h.hexdigest()


def first(pattern):
    hits = sorted(glob.glob(f"/kaggle/input/**/{pattern}", recursive=True))
    if not hits:
        raise SystemExit(f"missing input {pattern}")
    return Path(hits[0])


def locate(task, want, inner):
    """Copy the candidate into WORK. want is its SHA-256 or a prefix of it; inner is its path in the
    notebook output, e.g. submission.zip:dqi.kmb."""
    name = NAME[task]
    archive, _, member = inner.rpartition(":") if ":" in inner else ("", "", inner)
    zips = sorted(glob.glob(f"/kaggle/input/**/{Path(archive).name or '*.zip'}", recursive=True))
    if task != "chemistry":
        for path in sorted(glob.glob(f"/kaggle/input/**/{name}", recursive=True)):
            if digest(open(path, "rb")).startswith(want):
                shutil.copy(path, WORK / name)
                return path
        for path in zips:
            with zipfile.ZipFile(path) as z:
                for n in z.namelist():
                    if Path(n).name == name and digest(z.open(n)).startswith(want):
                        (WORK / name).write_bytes(z.read(n))
                        return f"{path}:{n}"
        raise SystemExit(f"no {name} with sha256 {want} in the attached inputs")
    for path in zips:
        with zipfile.ZipFile(path) as z:
            files = [n for n in z.namelist() if n.startswith(member.rstrip("/") + "/") and not n.endswith("/")]
            if any(n.endswith("submission.npz") for n in files):
                for n in files:
                    (WORK / "dfthcsos" / Path(n).name).write_bytes(z.read(n))
                return f"{path}:{member}"
    for path in sorted(glob.glob(f"/kaggle/input/**/{member}", recursive=True)):
        if (Path(path) / "submission.npz").exists():
            shutil.copytree(path, WORK / "dfthcsos", dirs_exist_ok=True)
            return path
    raise SystemExit(f"no dfthcsos folder at {inner} in the attached inputs")


def summary(text):
    """The verifiers print a JSON summary last, starting with a line '{'."""
    start = text.rfind("\n{")
    try:
        return json.loads(text[start + 1:] if start >= 0 else text)
    except ValueError:
        return {"status": "UNPARSED", "stdout_tail": text[-2000:]}


task = CANDIDATE["task"]
(WORK / "dfthcsos").mkdir(parents=True, exist_ok=True)
source = locate(task, CANDIDATE["sha256"], CANDIDATE["output_path"])
print("candidate from", source, flush=True)
target = WORK / NAME[task]
if CANDIDATE.get("copy"):
    # The verifier seeds its shots from the circuit's canonical .kmb, so the same circuit with
    # CANDIDATE["copy"] appended (an X-X pair) is equivalent, costs the same, and gets its own draw.
    sys.path.insert(0, str(first("kickmix/kickmix.so").parent))
    import kickmix as km
    def counts(c):
        s = c.operation_statistics()
        try:
            return dict(s.items())
        except Exception:
            return {"repr": repr(s)}

    kmx = WORK / "copy.kmx"
    c = km.Circuit.from_file(str(target))
    before = counts(c)
    c.to_file(str(kmx), format="kmx")
    del c
    with open(kmx, encoding="utf-8") as f:
        print("kmx X line:", next((line.strip() for line in f if line.startswith("X ")), None), flush=True)
    with open(kmx, "rb+") as f:
        f.seek(-1, 2)
        if f.read(1) != b"\n":
            f.write(b"\n")
        f.write(CANDIDATE["copy"].encode())
    c = km.Circuit.from_file(str(kmx), format="kmx")
    after = counts(c)
    c.to_file(str(target), format="kmb")
    del c
    kmx.unlink()
    source = f"{source} + {CANDIDATE['copy']!r}"
    print("copy:", source, digest(open(target, "rb")), flush=True)
    print("operation counts that changed:", {k: (before.get(k), after.get(k)) for k in set(before) | set(after)
                                              if before.get(k) != after.get(k)}, flush=True)
files = {f"dfthcsos/{p.name}" if task == "chemistry" else p.name: p for p in sorted(target.glob("*") if task == "chemistry" else [target])}
hashes = {n: digest(open(p, "rb")) for n, p in files.items()}

vroot = first("dqi/verify_submission_dqi.py").parent.parent
env = {**os.environ, "PYTHONPATH": f"{vroot}:{first('kickmix/kickmix.so').parent}"}
if task == "dqi":
    cmd = [sys.executable, str(vroot / "dqi/verify_submission_dqi.py"), str(target)]
    jobs = {f"dqi-{s or 'default'}": cmd + (["--salt", s] if s else []) for s in SALTS}
elif task == "invsqrt":
    jobs = {"invsqrt": [sys.executable, str(next((vroot / "invsqrt").glob("verify*.py"))), str(target)]}
else:
    jobs = {"dfthcsos": [sys.executable, "-m", "dfthcsos.verify", str(target)]}
# One verifier at a time: four DQI verifiers at once run out of memory and are killed (exit -9).
results = {}
for k, c in jobs.items():
    t0 = time.time()
    p = subprocess.run(c, env=env, capture_output=True, text=True)
    results[k] = dict(summary(p.stdout), exit_code=p.returncode, seconds=round(time.time() - t0), stderr_tail=p.stderr[-1500:])
    results[k].pop("shot_operation_counts", None)
    print(k, json.dumps(results[k], indent=1), flush=True)

with zipfile.ZipFile(OUT / "candidate.zip", "w", zipfile.ZIP_DEFLATED) as z:
    for n, p in files.items():
        z.write(p, n)
(OUT / "verify.json").write_text(json.dumps(dict(candidate=CANDIDATE, source=source, files=hashes, results=results), indent=1))
