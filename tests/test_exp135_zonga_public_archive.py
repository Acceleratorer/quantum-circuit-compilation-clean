import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def test_exp135_official_pass_still_fails_gate():
    receipt = json.loads((ROOT / "experiments/exp-135/receipt.json").read_text(encoding="utf-8"))
    verification = receipt["official_verification"]
    gate = receipt["gate_analysis"]
    assert verification["status"] == "PASS"
    assert verification["verified_shots"] == 4096
    assert verification["value_errors"] == 0
    assert verification["phase_errors"] == 0
    assert verification["num_qubits"] == 883
    assert gate["q_squared_times_t"] > gate["rank1_dqi_gate"]
    assert gate["conservative_score"] > gate["rank1_dqi_gate"]
    assert gate["submission"] is None
