import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def test_exp146_closes_dead_toffoli_lead():
    receipt = json.loads(
        (ROOT / "evals/2026-12-03-exp146-kozy-dead-toffoli-audit.json").read_text(
            encoding="utf-8"
        )
    )
    assert receipt["status"] == "closed_no_go_score_gate"
    assert receipt["invsqrt"]["official_verifier"] == "PASS"
    assert receipt["invsqrt"]["never_runs"] == 48
    assert receipt["invsqrt"]["safe_deletions"] == 0
    assert receipt["invsqrt"]["rotation_saving_per_shot"] < 1e-3
    assert receipt["dqi"]["changed"] is False
    assert "Do not submit" in receipt["decision"]
