"""Rebuild Diana v154 source generators and run Google's official verifiers."""

from __future__ import annotations

import hashlib
import json
import math
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tarfile
import tempfile
import time
import zipfile


OUT = Path("/kaggle/working/exp104")
BUILD_TIMEOUT_SECONDS = int(os.environ.get("QCCA_BUILD_TIMEOUT_SECONDS", "21600"))
KICKMIX_SHA256 = "c66b3216c4029e0cdfd09054306aa0feadf53ab2f50c1164e37f752874e5005e"
VERIFIER_SHA256 = "f14274bc0943fb9769ddb9fd25194e65"
SOURCE_ARCHIVES = {
    "dqi": ("dqi_source_targz.bin", "dziyanavalenta/q2026-v150-dqi-generator",
            "21735d33f3cb390453dcce2adcc01fbf377b32a7bb2ab618cba01c4a26dab808"),
    "chemistry": ("chemistry_source_targz.bin", "dziyanavalenta/q2026-v154-chemistry-generator",
                  "cbfc4d50ce5a8a9750019b256ca349e8192bf2102e8046cbb5f1b80b88bf24d0"),
    "invsqrt": ("isr_source_targz.bin", "dziyanavalenta/q2026-v154-isr-generator",
                "16fa277737a0974d5e2c5c474fdf71cf772a49a6aa2879ccbc211c5f33397a02"),
}
REFERENCES = {
    "invsqrt": 2076774.233715282,
    "dqi": 24439463583672.93,
    "dfthcsos": 3355599588.3155375,
}


def sha256_file(path: Path) -> str:
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def find_one(root: Path, name: str, parent_hint: str | None = None) -> Path:
    matches = [p for p in root.rglob(name) if p.is_file() and (parent_hint is None or parent_hint in p.as_posix())]
    if len(matches) != 1:
        raise RuntimeError(f"expected one {name} ({parent_hint}), found {len(matches)}")
    return matches[0]


def find_competition(input_root: Path) -> Path:
    matches = [p.parent.parent.parent for p in input_root.rglob("verify_submission_dqi.py")
               if p.parent.name == "dqi" and (p.parent.parent.parent / "kickmix" / "kickmix.so").is_file()]
    if len(matches) != 1:
        raise RuntimeError(f"expected one competition SDK, found {len(matches)}")
    return matches[0]


def safe_extract(archive: Path, destination: Path) -> Path:
    with tarfile.open(archive, "r:gz") as tar:
        tar.extractall(destination, filter="data")
    builds = [p for p in destination.rglob("build.py")
              if p.is_file() and (p.parent / "BUILD.json").is_file() and (p.parent / "README.md").is_file()]
    if len(builds) != 1:
        raise RuntimeError(f"expected one source build.py in {archive.name}, found {len(builds)}")
    return builds[0].parent


def sanitized_env(paths: list[Path]) -> dict[str, str]:
    env = os.environ.copy()
    for key in tuple(env):
        upper = key.upper()
        if upper == "KAGGLE_USERNAME" or any(x in upper for x in ("TOKEN", "SECRET", "PASSWORD", "CREDENTIAL", "API_KEY", "ACCESS_KEY")) or upper.endswith("_KEY"):
            env.pop(key, None)
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    env["OMP_NUM_THREADS"] = "1"
    env["OPENBLAS_NUM_THREADS"] = "1"
    env["MKL_NUM_THREADS"] = "1"
    env["PYTHONPATH"] = os.pathsep.join(str(p) for p in paths)
    return env


def build_source(task: str, archive: Path, destination: Path, record: dict) -> Path:
    destination.mkdir(parents=True, exist_ok=True)
    source_root = safe_extract(archive, destination / "source")
    out = destination / "built"
    run = subprocess.run([sys.executable, "-B", str(source_root / "build.py"), str(out)],
                         cwd=source_root, capture_output=True, text=True, timeout=BUILD_TIMEOUT_SECONDS)
    (destination / "build.stdout.log").write_text(run.stdout, encoding="utf-8")
    (destination / "build.stderr.log").write_text(run.stderr, encoding="utf-8")
    record["build_returncode"] = run.returncode
    record["build_seconds"] = round(time.monotonic() - record["started_monotonic"], 2)
    if run.returncode:
        raise RuntimeError(f"{task} source build failed; see {destination / 'build.stderr.log'}")
    if task == "dqi":
        output = out / "dqi.kmb"
    elif task == "invsqrt":
        output = out / "invsqrt.kmb"
    else:
        output = out / "dfthcsos"
    if not output.exists():
        raise RuntimeError(f"{task} source build produced no {output}")
    record["output_sha256"] = sha256_file(output) if output.is_file() else {
        p.name: sha256_file(p) for p in sorted(output.glob("*")) if p.is_file()
    }
    return output


def parse_json(text: str) -> dict:
    decoder = json.JSONDecoder()
    payload = None
    for index, char in enumerate(text):
        if char != "{":
            continue
        try:
            item, _ = decoder.raw_decode(text[index:])
        except json.JSONDecodeError:
            continue
        if isinstance(item, dict) and "status" in item:
            payload = item
    if payload is None:
        raise RuntimeError("verifier produced no JSON status")
    return payload


def run_verifier(name: str, args: list[str], cwd: Path, env: dict[str, str], log: Path) -> dict:
    started = time.monotonic()
    run = subprocess.run([sys.executable, "-B", *args], cwd=cwd, env=env,
                         stdout=log.open("w", encoding="utf-8"), stderr=subprocess.STDOUT,
                         timeout=7200)
    payload = parse_json(log.read_text(encoding="utf-8"))
    payload["process_returncode"] = run.returncode
    payload["seconds"] = round(time.monotonic() - started, 2)
    return payload


def write_archive(submission: Path) -> dict[str, str]:
    members = ["invsqrt.kmb", "dqi.kmb", *[f"dfthcsos/angle_k_{k}.kmb" for k in range(15)], "dfthcsos/submission.npz"]
    hashes = {}
    with zipfile.ZipFile(OUT / "submission.zip", "w", compression=zipfile.ZIP_DEFLATED) as archive:
        for name in members:
            path = submission / Path(name)
            if not path.is_file():
                raise RuntimeError(f"missing submission member {name}")
            info = zipfile.ZipInfo(name, date_time=(1980, 1, 1, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o100644 << 16
            with path.open("rb") as source, archive.open(info, "w") as target:
                shutil.copyfileobj(source, target, 1 << 20)
            hashes[name] = sha256_file(path)
    return hashes


def main() -> None:
    if OUT.exists():
        raise RuntimeError(f"refusing to reuse {OUT}")
    OUT.mkdir(parents=True)
    input_root = Path("/kaggle/input")
    competition = find_competition(input_root)
    kickmix = competition / "kickmix" / "kickmix.so"
    if sha256_file(kickmix) != KICKMIX_SHA256:
        raise RuntimeError("competition kickmix hash changed")
    verifier = competition / "verifiers" / "dqi" / "verify_submission_dqi.py"
    if sha256_file(verifier) != "f14274bc0943fb9769ddb01131be6063191a15009fe1caf1d4bdd9fd25194e65":
        raise RuntimeError("competition DQI verifier hash changed")

    blocked_reads: list[str] = []
    def audit(event: str, args: tuple[object, ...]) -> None:
        if event != "open" or not args or isinstance(args[0], int):
            return
        path = os.fsdecode(args[0]).replace("\\", "/")
        if path.startswith("/kaggle/input/") and path.lower().endswith((".kmb", ".kmx")):
            blocked_reads.append(path)
            raise PermissionError(f"public input circuit read blocked: {path}")
    sys.addaudithook(audit)

    records = {}
    built: dict[str, Path] = {}
    started = time.monotonic()
    for task, (filename, slug, expected) in SOURCE_ARCHIVES.items():
        archive = find_one(input_root, filename, slug)
        if sha256_file(archive) != expected:
            raise RuntimeError(f"{task} source archive hash changed")
        rec = {"dataset": slug, "archive_sha256": expected, "compiled_input_used": False,
               "started_monotonic": time.monotonic()}
        built[task] = build_source(task, archive, OUT / "builds" / task, rec)
        rec.pop("started_monotonic", None)
        records[task] = rec

    submission = OUT / "submission"
    (submission / "dfthcsos").mkdir(parents=True)
    shutil.copyfile(built["invsqrt"] / "invsqrt.kmb", submission / "invsqrt.kmb")
    shutil.copyfile(built["dqi"] / "dqi.kmb", submission / "dqi.kmb")
    for k in range(15):
        shutil.copyfile(built["chemistry"] / f"angle_k_{k}.kmb", submission / "dfthcsos" / f"angle_k_{k}.kmb")
    shutil.copyfile(built["chemistry"] / "submission.npz", submission / "dfthcsos" / "submission.npz")

    env = sanitized_env([competition / "kickmix", competition / "verifiers"])
    results = {
        "invsqrt": run_verifier("invsqrt", ["invsqrt/verify_submission_invsqrt.py", str(submission / "invsqrt.kmb"), "--max-workers", "4"], competition / "verifiers", env, OUT / "verify-invsqrt.log"),
        "dqi": run_verifier("dqi", ["dqi/verify_submission_dqi.py", str(submission / "dqi.kmb"), "--max-workers", "4"], competition / "verifiers", env, OUT / "verify-dqi.log"),
        "dfthcsos": run_verifier("dfthcsos", ["dfthcsos/verify.py", str(submission / "dfthcsos")], competition / "verifiers", env, OUT / "verify-chemistry.log"),
    }
    scores = {name: float(result["score"]) for name, result in results.items()}
    projection = math.prod(REFERENCES[name] / scores[name] for name in REFERENCES) ** (1 / 3)
    member_hashes = write_archive(submission)
    receipt = {
        "experiment": "exp-104",
        "status": "PASS" if all(result.get("status") == "PASS" for result in results.values()) else "VERIFIER_FAILURE",
        "source": records,
        "verifiers": results,
        "score": {"reference_geometric_projection": projection, "component_scores": scores, "references": REFERENCES},
        "blocked_public_circuit_reads": blocked_reads,
        "archive": {"sha256": sha256_file(OUT / "submission.zip"), "members": member_hashes},
        "seconds": round(time.monotonic() - started, 2),
    }
    (OUT / "receipt.json").write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(receipt, indent=2), flush=True)


if __name__ == "__main__":
    main()
