"""Audit Atakan's public V5 archive and its published verifier receipts."""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
DEFAULT_ARCHIVE = ROOT / "tmp/public-refresh-20270101-0336Z/atakan-latest-output/submission.zip"
REFERENCES = (2076774.233715282, 24439463583672.93, 3355599588.3155365)
TEAM_BEST = 34.03373


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def load_report(name: str) -> dict:
    return json.loads((HERE / "reports" / name).read_text(encoding="utf-8"))


def panel_score(invsqrt: float, dqi: float, chemistry: float) -> float:
    return math.prod(ref / cost for ref, cost in zip(REFERENCES, (invsqrt, dqi, chemistry), strict=True)) ** (1 / 3)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", nargs="?", type=Path, default=DEFAULT_ARCHIVE)
    parser.add_argument("--extra-dqi-report", type=Path)
    parser.add_argument("--extra-chemistry-report", type=Path)
    parser.add_argument("--targeted-dqi-audit", type=Path)
    parser.add_argument("--submission-receipt", type=Path)
    args = parser.parse_args()

    manifest = json.loads((HERE / "archive_manifest.json").read_text(encoding="utf-8"))
    archive_hash = digest(args.archive.read_bytes())
    if archive_hash != manifest["archive_sha256"]:
        raise SystemExit("Archive SHA-256 does not match the pinned manifest.")

    with zipfile.ZipFile(args.archive) as archive:
        bad_member = archive.testzip()
        if bad_member is not None:
            raise SystemExit(f"ZIP CRC failed for {bad_member}.")
        members = {name: digest(archive.read(name)) for name in archive.namelist()}
    expected = {member["name"]: member["sha256"] for member in manifest["members"]}
    if members != expected or len(members) != 18:
        raise SystemExit("Archive member names or hashes do not match the pinned manifest.")

    inv_panels = [load_report("invsqrt-full.json"), load_report("invsqrt-alternate-full.json")]
    dqi_panels = [load_report("dqi-full.json"), load_report("dqi-alternate-full.json")]
    chemistry = load_report("dfthcsos-full.json")
    chemistry_alt = load_report("dfthcsos-alternate-full.json")

    inv_hash = members["invsqrt.kmb"]
    dqi_hash = members["dqi.kmb"]
    npz_hash = members["dfthcsos/submission.npz"]
    if not all(r["status"] == "PASS" and r["circuit_sha256"] == inv_hash and r["verified_shots"] == 200540928 for r in inv_panels):
        raise SystemExit("InvSqrt public full-domain reports do not match the archive.")
    if not all(r["status"] == "PASS" and r["circuit_sha256"] == dqi_hash and r["value_errors"] == 0 and r["phase_errors"] == 0 for r in dqi_panels):
        raise SystemExit("DQI public reports do not match the archive or contain errors.")
    if not all(r["status"] == "PASS" for r in (chemistry, chemistry_alt)):
        raise SystemExit("Chemistry public reports do not pass.")

    estimates = [
        panel_score(inv["score"], dqi["score"], chem["score"])
        for inv, dqi, chem in zip(inv_panels, dqi_panels, (chemistry, chemistry_alt), strict=True)
    ]
    extra_dqi = None
    extra_dqi_gate = None
    if args.extra_dqi_report is not None:
        extra_dqi = json.loads(args.extra_dqi_report.read_text(encoding="utf-8"))
        if extra_dqi["circuit_sha256"] != dqi_hash:
            raise SystemExit("Extra local DQI report does not match the archived circuit.")
        if extra_dqi["status"] != "PASS":
            extra_dqi_gate = "FAIL_VERIFIER_STATUS"
        elif extra_dqi["value_errors"] or extra_dqi["phase_errors"]:
            extra_dqi_gate = "FAIL_NONZERO_ERRORS"
        else:
            extra_dqi_gate = "PASS_ZERO_ERRORS"
    extra_chemistry = None
    if args.extra_chemistry_report is not None:
        extra_chemistry = json.loads(args.extra_chemistry_report.read_text(encoding="utf-8"))
        if not (extra_chemistry["status"] == "PASS"
                and extra_chemistry["submission_sha256"] == chemistry["submission_sha256"]):
            raise SystemExit("Extra local chemistry report does not pass for the archived submission.")
    targeted_dqi = None
    if args.targeted_dqi_audit is not None:
        targeted = json.loads(args.targeted_dqi_audit.read_text(encoding="utf-8"))
        if targeted.get("members", {}).get("dqi.kmb") != dqi_hash:
            raise SystemExit("Targeted DQI audit does not identify the archived circuit.")
        split = targeted["split_readout"]
        targeted_dqi = {
            "audit_sha256": digest(args.targeted_dqi_audit.read_bytes()),
            "dqi_sha256": dqi_hash,
            "paired_shots": split["paired_shots"],
            "paired_value_errors": split["paired_value_errors"],
            "previous_dqi_sha256": split["previous_dqi"],
            "scope": "Targeted paired-readout audit, separate from the official verifier panels.",
        }
    submission = None
    if args.submission_receipt is not None:
        submission = json.loads(args.submission_receipt.read_text(encoding="utf-8"))
        if submission.get("archive_sha256") != archive_hash:
            raise SystemExit("Kaggle submission receipt does not identify the audited archive.")
    dqi_runs = dqi_panels + ([extra_dqi] if extra_dqi is not None else [])
    dqi_costs = [r["score"] for r in dqi_runs]
    dqi_error_rates = [r["effective_error_rate"] for r in dqi_runs]
    dqi_toffoli_counts = [r["toffoli_count"] for r in dqi_runs]
    if extra_dqi_gate and extra_dqi_gate.startswith("FAIL_"):
        audit_status = "PUBLIC_PANELS_PASS_LOCAL_DQI_ZERO_ERROR_GATE_FAIL"
    elif extra_dqi_gate == "PASS_ZERO_ERRORS":
        audit_status = "PASS_ARCHIVE_AND_THREE_DQI_RUNS"
    else:
        audit_status = "PASS_ARCHIVE_AND_TWO_PANEL_REPORTS"
    result = {
        "status": audit_status,
        "archive_sha256": archive_hash,
        "archive_bytes": args.archive.stat().st_size,
        "member_count": len(members),
        "crc_pass": True,
        "components": {"invsqrt_sha256": inv_hash, "dqi_sha256": dqi_hash, "chemistry_npz_sha256": npz_hash},
        "invsqrt_full_domain_shots_each": [r["verified_shots"] for r in inv_panels],
        "dqi_reports": [{"score": r["score"], "shots": r["verified_shots"], "value_errors": r["value_errors"], "phase_errors": r["phase_errors"]} for r in dqi_panels],
        "dqi_run_summary": {
            "run_count": len(dqi_runs),
            "cost_mean": sum(dqi_costs) / len(dqi_costs),
            "cost_range": [min(dqi_costs), max(dqi_costs)],
            "effective_error_rate_mean": sum(dqi_error_rates) / len(dqi_error_rates),
            "effective_error_rate_range": [min(dqi_error_rates), max(dqi_error_rates)],
            "toffoli_count_mean": sum(dqi_toffoli_counts) / len(dqi_toffoli_counts),
            "toffoli_count_range": [min(dqi_toffoli_counts), max(dqi_toffoli_counts)],
        },
        "chemistry_costs": [chemistry["score"], chemistry_alt["score"]],
        "chemistry_submission_sha256": [chemistry["submission_sha256"], chemistry_alt["submission_sha256"]],
        "panel_composite_estimates": estimates,
        "mean_panel_estimate": sum(estimates) / len(estimates),
        "team_best_public_score": TEAM_BEST,
        "mean_estimate_delta": sum(estimates) / len(estimates) - TEAM_BEST,
        "extra_local_dqi_report": extra_dqi,
        "extra_local_dqi_gate": extra_dqi_gate,
        "extra_local_chemistry_report": extra_chemistry,
        "targeted_dqi_audit": targeted_dqi,
        "kaggle_submission": submission,
        "scope": "Reference-cost estimates from two upstream full verifier panels; not a Kaggle leaderboard score.",
    }
    (HERE / "result.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
