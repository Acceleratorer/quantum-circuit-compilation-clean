import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def test_exp140_public_lead_is_recorded_and_rejected_by_source_gate():
    receipt = json.loads((ROOT / "evals/2026-12-03-exp140-jackvd-dqi-lead.json").read_text(encoding="utf-8"))
    assert receipt["status"] == "closed_no_go_source_gate"
    assert receipt["source"]["downloaded_code_executed"] is False
    assert receipt["source"]["downloaded_code_copied"] is False
    assert receipt["candidate"]["value_errors"] == 0
    assert receipt["candidate"]["phase_errors"] == 0
    assert receipt["candidate"]["default_cost"] > receipt["comparison"]["derived_source_owned_tie_target"]
    assert receipt["comparison"]["required_reduction_from_default_to_gate"] > 0.15
    assert "Do not submit" in receipt["decision"]
