import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def test_exp141_micro_tweak_is_below_gate():
    receipt = json.loads((ROOT / "evals/2026-12-03-exp141-hedge-wizardry.json").read_text(encoding="utf-8"))
    assert receipt["status"] == "closed_no_go_score_gate"
    assert receipt["latest_entries"]["HW-31"]["mean_toffoli_delta"] == -99.9
    assert receipt["screen"]["projected_cost_fixed_r"] > receipt["screen"]["derived_source_owned_tie_target"]
    assert receipt["source"]["downloaded_code_executed"] is False
