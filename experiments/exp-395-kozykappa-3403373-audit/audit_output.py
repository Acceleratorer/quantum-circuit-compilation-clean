"""Audit the new Kozykappa public portfolio output against exp-364."""
from __future__ import annotations

import argparse
import hashlib
import json
import re
from pathlib import Path
from zipfile import ZipFile


ROOT = Path(__file__).resolve().parents[2]
OUTPUT = ROOT.parent / "kaggle_kozykappa_3403373"
BASELINE = ROOT.parent / "public-rescan-20261231/avazaku-cx-cancel/output/submission.zip"
RECEIPT = ROOT / "evals/2026-12-31-exp395-kozykappa-3403373-audit.json"
LOCAL_LOGS = Path(__file__).resolve().parent / "logs"
LOCAL_DFTHCSOS = LOCAL_LOGS / "local_dfthcsos_candidate.json"
EXPECTED_BASELINE_SHA = "d3e4d4cf749f30a4073b5940f928081d10466010dcaeace1731f0dc13e4cfd38"
EXPECTED_CANDIDATE_SHA = "cc34fff42da2d3b5b55734141f3872f676cb24529815a247a138c27673b5a354"
CURRENT_DQI_SHA = "0ace79afe56467951eb891743bb7fe2946393da5f4d7aefb32f8e48a600d83fe"
CURRENT_INVSQRT_SHA = "1cfa2a721d0c22676dfacfcb7e72eb68e003c2a398308d2e90f82ad2a2f49e3f"
CURRENT_CHEM_SHA = "0fd9ad9c1d4ad2d4a29a2347d23c9231e0cbb806f90de6d29512e3166f3d3881"


def file_sha(path: Path) -> str:
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def zip_manifest(path: Path) -> tuple[dict[str, dict[str, object]], bool]:
    with ZipFile(path) as archive:
        crc_ok = archive.testzip() is None
        manifest: dict[str, dict[str, object]] = {}
        for name in archive.namelist():
            if name.endswith("/"):
                continue
            digest = hashlib.sha256()
            with archive.open(name) as member:
                for chunk in iter(lambda: member.read(1024 * 1024), b""):
                    digest.update(chunk)
            manifest[name] = {
                "sha256": digest.hexdigest(),
                "bytes": archive.getinfo(name).file_size,
            }
    return manifest, crc_ok


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--candidate-dir", type=Path, default=OUTPUT)
    parser.add_argument("--baseline-zip", type=Path, default=BASELINE)
    args = parser.parse_args()

    candidate_zip = args.candidate_dir / "submission.zip"
    carry_path = args.candidate_dir / "carry_audit.json"
    log_path = args.candidate_dir / "34-03373-reducing-chemistry-instructions.log"
    carry = json.loads(carry_path.read_text(encoding="utf-8"))

    baseline_sha = file_sha(args.baseline_zip)
    candidate_sha = file_sha(candidate_zip)
    baseline, baseline_crc = zip_manifest(args.baseline_zip)
    candidate, candidate_crc = zip_manifest(candidate_zip)
    assert baseline_sha == EXPECTED_BASELINE_SHA, baseline_sha
    assert candidate_sha == EXPECTED_CANDIDATE_SHA, candidate_sha
    assert baseline_crc and candidate_crc
    assert set(baseline) == set(candidate) and len(candidate) == 18
    changed = [name for name in sorted(candidate) if baseline[name]["sha256"] != candidate[name]["sha256"]]
    unchanged = [name for name in sorted(candidate) if baseline[name]["sha256"] == candidate[name]["sha256"]]
    assert unchanged == ["dqi.kmb"]
    assert candidate["dqi.kmb"]["sha256"] == CURRENT_DQI_SHA
    assert baseline["invsqrt.kmb"]["sha256"] == CURRENT_INVSQRT_SHA
    assert baseline["dfthcsos/submission.npz"]["sha256"] == CURRENT_CHEM_SHA

    candidate_chem_sha = candidate["dfthcsos/submission.npz"]["sha256"]
    paired = carry["paired"]
    assert len(paired) == 2 and all(len(pair) == 2 for pair in paired)
    invsqrt_receipts = [pair[0] for pair in paired]
    dqi_receipts = [pair[1] for pair in paired]
    assert all(item["status"] == "PASS" and item["verified_shots"] == 200_540_928 for item in invsqrt_receipts)
    assert all(item["status"] == "PASS" and item["verified_shots"] == 102_400 for item in dqi_receipts)
    assert all(item["circuit_sha256"] == candidate["invsqrt.kmb"]["sha256"] for item in invsqrt_receipts)
    assert all(item["circuit_sha256"] == CURRENT_DQI_SHA for item in dqi_receipts)
    parent, result = carry["parent"], carry["candidate"]
    assert parent["status"] == result["status"] == "PASS"
    assert result["verified_shots"] == 78_016
    # DFTHCSOS reports a canonical digest over parsed circuits, factorization,
    # and the tree. It is deliberately not the byte hash of the packed NPZ.
    canonical_chem_digest = result["submission_sha256"]
    assert re.fullmatch(r"[0-9a-f]{64}", canonical_chem_digest)

    local_dfthcsos = None
    if LOCAL_DFTHCSOS.is_file():
        local_dfthcsos = json.loads(LOCAL_DFTHCSOS.read_text(encoding="utf-8"))
        assert local_dfthcsos["status"] == "PASS"
        assert local_dfthcsos["verified_shots"] == result["verified_shots"]
        assert local_dfthcsos["submission_sha256"] == canonical_chem_digest
        assert local_dfthcsos["score"] == result["score"]

    score_estimates = [float(x) for x in re.findall(r"Local panel estimate ([0-9.]+)", log_path.read_text(encoding="utf-8"))]
    assert len(score_estimates) == 2
    chemistry_delta = parent["score"] - result["score"]
    receipt = {
        "experiment": "exp-395-kozykappa-3403373-audit",
        "source": "https://www.kaggle.com/code/kozykappa/34-03373-reducing-chemistry-instructions",
        "output_run_utc": "2026-12-31T21:32:00Z",
        "baseline": {
            "submission_ref": 60773620,
            "score": 34.03365,
            "archive_sha256": baseline_sha,
            "archive_members": len(baseline),
            "zip_crc_pass": baseline_crc,
        },
        "candidate": {
            "archive_sha256": candidate_sha,
            "archive_members": len(candidate),
            "zip_crc_pass": candidate_crc,
            "local_panel_score_estimates": score_estimates,
            "kaggle_score": None,
            "submitted": False,
        },
        "member_comparison": {
            "same_names": True,
            "unchanged_members": unchanged,
            "changed_member_count": len(changed),
            "changed_members": {
                name: {"baseline_sha256": baseline[name]["sha256"], "candidate_sha256": candidate[name]["sha256"]}
                for name in changed
            },
            "candidate_dqi_sha256": candidate["dqi.kmb"]["sha256"],
            "candidate_invsqrt_sha256": candidate["invsqrt.kmb"]["sha256"],
            "candidate_chemistry_weights_sha256": candidate_chem_sha,
            "candidate_chemistry_verifier_canonical_sha256": canonical_chem_digest,
        },
        "component_receipts": {
            "invsqrt_pass_shots": invsqrt_receipts[0]["verified_shots"],
            "invsqrt_all_receipts_pass": True,
            "dqi_pass_shots_per_receipt": dqi_receipts[0]["verified_shots"],
            "dqi_all_receipts_pass": True,
            "chemistry_pass_shots": result["verified_shots"],
            "chemistry_score_before": parent["score"],
            "chemistry_score_after": result["score"],
            "chemistry_cost_improvement": chemistry_delta,
            "chemistry_canonical_digest": canonical_chem_digest,
        },
        "official_verification": {
            "local_dfthcsos": None if local_dfthcsos is None else {
                "verifier": "tmp/competition_data_refresh/verifiers/dfthcsos/verify.py",
                "verifier_sha256": "0775be7a528922367caebe9e4d051d6199811f1aefeaa4b793eaaa4621b8ec9d",
                "command": "python dfthcsos/verify.py <candidate-extracted>/dfthcsos",
                "working_directory": "tmp/competition_data_refresh/verifiers",
                "stdout_file": "experiments/exp-395-kozykappa-3403373-audit/logs/local_dfthcsos_candidate.json",
                "status": local_dfthcsos["status"],
                "verified_shots": local_dfthcsos["verified_shots"],
                "score": local_dfthcsos["score"],
                "submission_sha256": local_dfthcsos["submission_sha256"],
            },
            "carried_invsqrt_and_dqi": {
                "evidence_file": "experiments/exp-395-kozykappa-3403373-audit/logs/carry_audit.json",
                "evidence_sha256": file_sha(LOCAL_LOGS / "carry_audit.json") if (LOCAL_LOGS / "carry_audit.json").is_file() else None,
                "invsqrt_verifier_sha256": "ddef520dec6b68d1cf0a6f328ddd36d79eb84570b9192cf3f7acaf073f06733a",
                "dqi_verifier_sha256": "f14274bc0943fb9769ddb01131be6063191a15009fe1caf1d4bdd9fd25194e65",
                "locally_rerun": False,
                "reason": "The candidate archive carries two full-shot PASS receipts for each byte-identified circuit; the local Windows verifier path is serial because the official workers require fork.",
            },
        },
        "decision": "NO_SUBMISSION_SCORE_NOT_BEATEN",
        "reason": "The output has no Kaggle score. Its local panel estimates round to the existing 34.03365 or lower, and the candidate changes multiple public components; no verified board improvement is established.",
    }
    RECEIPT.write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(receipt, indent=2))


if __name__ == "__main__":
    main()
