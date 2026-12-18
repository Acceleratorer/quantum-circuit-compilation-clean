import json
from pathlib import Path


def test_exp198_cost_gate_is_stronger_than_exp196():
    summary = json.loads(
        (Path(__file__).parents[1] / "evals/2026-12-18-exp198/summary.json").read_text()
    )
    verification = summary["official_verification"]
    assert verification["verified_shots"] == 102400
    assert verification["dqi_value_errors"] == 0
    assert verification["dqi_phase_errors"] == 0
    assert verification["dqi_score"] < 304980703516.5587
    assert verification["chemistry_score"] < 244110294.20256537
    assert summary["projected_public_score"]["default"] > 33.64318
