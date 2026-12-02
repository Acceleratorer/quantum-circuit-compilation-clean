"""Verify the newly published 6f292c66 DQI circuit."""
from __future__ import annotations

import hashlib
import json
import lzma
import os
import shutil
import subprocess
import sys
from pathlib import Path

EXPECTED_SHA256 = "6f292c66cf0b24c0c462aafbb499e050c5dd45274fa712bdcdcb59eb6679c03e"


def sha256(path: Path) -> str:
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def main() -> None:
    out = Path("/kaggle/working/exp123")
    out.mkdir(parents=True, exist_ok=False)
    candidates = sorted(Path("/kaggle/input").rglob("dqi_6f292c66.kmb.xz"))
    if len(candidates) != 1:
        raise RuntimeError(f"expected one compressed candidate, found {candidates}")
    compressed = candidates[0]
    circuit = out / "dqi_6f292c66.kmb"
    with lzma.open(compressed, "rb") as source, circuit.open("wb") as target:
        shutil.copyfileobj(source, target)
    digest = sha256(circuit)
    if digest != EXPECTED_SHA256:
        raise RuntimeError(f"candidate hash mismatch: {digest}")

    verifier_matches = sorted(Path("/kaggle/input").rglob("verify_submission_dqi.py"))
    verifier_matches = [p for p in verifier_matches if p.parent.name == "dqi"]
    if len(verifier_matches) != 1:
        raise RuntimeError(f"expected one official DQI verifier, found {verifier_matches}")
    verifier = verifier_matches[0]
    competition_root = verifier.parents[2]
    env = dict(os.environ)
    env["PYTHONPATH"] = os.pathsep.join((str(competition_root / "kickmix"), str(competition_root / "verifiers")))
    result = subprocess.run(
        [sys.executable, "-B", str(verifier), str(circuit), "--max-workers", "4"],
        cwd=competition_root,
        env=env,
        capture_output=True,
        text=True,
        timeout=7200,
        check=False,
    )
    (out / "verify.stdout").write_text(result.stdout, encoding="utf-8")
    (out / "verify.stderr").write_text(result.stderr, encoding="utf-8")
    try:
        verification = json.loads(result.stdout)
    except json.JSONDecodeError as exc:
        raise RuntimeError("official verifier did not return JSON") from exc

    receipt = {
        "experiment": "exp-123",
        "status": "PASS" if result.returncode == 0 and verification.get("status") == "PASS" else "FAIL",
        "source_dataset": "konradbhopenottaken/qcc-light-mu-selector-dqi",
        "compressed_input": str(compressed),
        "candidate_sha256": digest,
        "official_verifier": verification,
        "compiled_only": True,
    }
    (out / "result.json").write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(receipt, indent=2), flush=True)
    if receipt["status"] != "PASS":
        raise RuntimeError("official DQI verification failed")


if __name__ == "__main__":
    main()
