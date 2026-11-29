"""Build Rithvik's DQI source outputs and run the official verifier."""
from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import time
import zipfile


SOURCE_DATASET = "rithvikredrouthu/qcc-milestone-generators"
EXPECTED = {
    "dqi_175a61e31f5a.kmb": "175a61e31f5ac33e2869c2d945caf194c12e1011a50588855e71546b16042099",
    "dqi_47480efbb7b9.kmb": "47480efbb7b94b337304ac57acbc4e1b604259b95a6d7402e35ab7c9ba750204",
}
EXPECTED_VERIFIER_SHA256 = "f14274bc0943fb9769ddb01131be6063191a15009fe1caf1d4bdd9fd25194e65"
EXPECTED_KICKMIX_SHA256 = "c66b3216c4029e0cdfd09054306aa0feadf53ab2f50c1164e37f752874e5005e"
BASELINE_PROJECTION = 31.798180509655666
BASELINE_DQI_COST = 336559961203.1761
LEADER_SCORE = 34.83858


def sha256(path: Path) -> str:
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def write_result(out: Path, result: dict) -> None:
    (out / "result.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2), flush=True)


def main() -> None:
    started = time.monotonic()
    out = Path("/kaggle/working/exp102")
    if out.exists():
        raise RuntimeError(f"refusing to reuse {out}")
    out.mkdir(parents=True)

    input_root = Path("/kaggle/input")
    competition = Path("/kaggle/input/google-verifiable-quantum-circuit-compilation")
    source_matches = [p.parent for p in input_root.rglob("build.sh") if p.parent.name == "dqi"]
    source = source_matches[0] if len(source_matches) == 1 else input_root / "qcc-milestone-generators" / "dqi"
    verifier_matches = list(input_root.rglob("verify_submission_dqi.py"))
    competition_verifiers = [
        p for p in verifier_matches
        if (p.parents[2] / "kickmix/kickmix.so").is_file()
    ]
    verifier = competition_verifiers[0] if len(competition_verifiers) == 1 else competition / "verifiers/dqi/verify_submission_dqi.py"
    competition = verifier.parents[2]
    kickmix = competition / "kickmix/kickmix.so"
    if not source.is_dir() or not (source / "build.sh").is_file():
        raise RuntimeError(f"missing DQI source under {source}")
    if not verifier.is_file() or not kickmix.is_file():
        raise RuntimeError("missing official competition runtime")
    if sha256(verifier) != EXPECTED_VERIFIER_SHA256:
        raise RuntimeError("official verifier hash mismatch")
    if sha256(kickmix) != EXPECTED_KICKMIX_SHA256:
        raise RuntimeError("official kickmix hash mismatch")

    run_root = Path(tempfile.mkdtemp(prefix="exp102-rithvik-dqi-"))
    # The published snapshot keeps the Syed source at src/gen/syed while one
    # native adapter imports the same tree as snap/gapb-simple-middle/syed_complete.
    # Materialize that source-only alias in writable scratch before invoking the
    # documented build recipe; no compiled circuit is introduced.
    build_source = run_root / "dqi"
    shutil.copytree(source, build_source)
    syed_complete = build_source / "src/gen/snap/gapb-simple-middle/syed_complete"
    if not syed_complete.exists():
        shutil.copytree(build_source / "src/gen/syed", syed_complete)
    kit_zip = build_source / "src/kit.zip"
    with zipfile.ZipFile(kit_zip, "w", compression=zipfile.ZIP_DEFLATED) as z:
        kit_root = build_source / "src/kit"
        for path in sorted(kit_root.rglob("*")):
            if path.is_file():
                z.write(path, path.relative_to(kit_root).as_posix())
    build_verifiers = run_root / "verifiers"
    shutil.copytree(competition / "verifiers", build_verifiers)
    shutil.copyfile(kickmix, build_verifiers / "dqi/kickmix.so")
    # build.sh requires a python3.13 executable beside PY. A symlink keeps the
    # runtime interpreter and the published recipe aligned on Kaggle images.
    bin_dir = run_root / "bin"
    bin_dir.mkdir()
    py313 = bin_dir / "python3.13"
    py313.symlink_to(sys.executable)
    (bin_dir / "python").symlink_to(sys.executable)
    build_out = run_root / "out"
    env = dict(os.environ)
    env.update({
        "PY": str(py313),
        "VERIFIERS": str(build_verifiers),
        "KEEP": "1",
        "PYTHONPATH": os.pathsep.join((str(competition / "kickmix"), str(competition / "verifiers"))),
    })
    build = subprocess.run(
        ["bash", str(build_source / "build.sh"), str(build_out)],
        cwd=build_source,
        env=env,
        capture_output=True,
        text=True,
        timeout=7200,
    )
    (out / "build.stdout.log").write_text(build.stdout, encoding="utf-8")
    (out / "build.stderr.log").write_text(build.stderr, encoding="utf-8")
    if build.returncode:
        work_logs = build_out / "work"
        if work_logs.is_dir():
            for log in work_logs.rglob("*.log"):
                target = out / "work-logs" / log.relative_to(work_logs)
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(log, target)
        result = {
            "experiment": "exp-102",
            "status": "SOURCE_BUILD_FAILED",
            "exit_code": build.returncode,
            "stdout_tail": build.stdout[-4000:],
            "stderr_tail": build.stderr[-4000:],
            "seconds": round(time.monotonic() - started, 2),
        }
        write_result(out, result)
        raise RuntimeError("Rithvik DQI source build failed")

    env["PYTHONPATH"] = os.pathsep.join((str(competition / "kickmix"), str(competition / "verifiers")))
    records = []
    for name, expected_hash in EXPECTED.items():
        candidate = build_out / name
        if not candidate.is_file():
            raise RuntimeError(f"missing build output {name}")
        candidate_hash = sha256(candidate)
        shutil.copyfile(candidate, out / name)
        verify = subprocess.run(
            [sys.executable, "-B", str(verifier), str(candidate), "--max-workers", "1"],
            cwd=competition,
            env=env,
            capture_output=True,
            text=True,
            timeout=7200,
        )
        (out / f"{name}.stdout.json").write_text(verify.stdout, encoding="utf-8")
        (out / f"{name}.stderr.log").write_text(verify.stderr, encoding="utf-8")
        try:
            verification = json.loads(verify.stdout)
        except json.JSONDecodeError as exc:
            raise RuntimeError(f"verifier did not return JSON for {name}") from exc
        records.append({
            "name": name,
            "expected_sha256": expected_hash,
            "candidate_sha256": candidate_hash,
            "hash_match": candidate_hash == expected_hash,
            "returncode": verify.returncode,
            "official_verifier": verification,
        })

    result = {
        "experiment": "exp-102",
        "status": "SOURCE_BUILD_AND_OFFICIAL_VERIFIER_PASS"
        if all(r["hash_match"] and r["returncode"] == 0 and r["official_verifier"].get("status") == "PASS" for r in records)
        else "SOURCE_OR_VERIFIER_FAILED",
        "source": {
            "dataset": SOURCE_DATASET,
            "path": "dqi/",
            "license": "Apache-2.0",
            "compiled_input_used": False,
            "internet_enabled": False,
        },
        "outputs": records,
        "comparison": [],
        "seconds": round(time.monotonic() - started, 2),
    }
    for r in records:
        v = r["official_verifier"]
        if v.get("status") == "PASS":
            cost = float(v["score"])
            tie_gate = BASELINE_DQI_COST * (BASELINE_PROJECTION / LEADER_SCORE) ** 3
            result["comparison"].append({
                "name": r["name"],
                "dqi_score": cost,
                "dqi_mean_toffolis": float(v["toffoli_count"]),
                "dqi_qubits": int(v["num_qubits"]),
                "value_errors": int(v["value_errors"]),
                "phase_errors": int(v["phase_errors"]),
                "tie_gate": tie_gate,
                "above_tie_gate_pct": (cost / tie_gate - 1.0) * 100.0,
                "s001_projection_if_other_components_fixed": BASELINE_PROJECTION * (BASELINE_DQI_COST / cost) ** (1.0 / 3.0),
                "meets_tie_gate": cost <= tie_gate,
            })
    write_result(out, result)
    if result["status"] != "SOURCE_BUILD_AND_OFFICIAL_VERIFIER_PASS":
        raise RuntimeError("source build or official verifier failed")


if __name__ == "__main__":
    main()
