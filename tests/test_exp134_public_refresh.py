import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def test_exp134_is_reproducible_but_dqi_gate_rejects_submission():
    receipt = json.loads((ROOT / "experiments/exp-134/receipt.json").read_text())
    assert receipt["archive"]["crc_testzip"] == "PASS"
    assert receipt["archive"]["member_count"] == 18
    assert receipt["components"]["dqi"]["status"] == "PASS"
    assert receipt["components"]["dqi"]["score"] > receipt["gate"]["current_dqi_gate"]
    assert receipt["submission"] is None
