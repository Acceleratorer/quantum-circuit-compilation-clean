import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def test_exp133_rejects_portfolio_before_submission():
    receipt = json.loads((ROOT / "experiments/exp-133/receipt.json").read_text())
    assert receipt["submission"] is None
    assert receipt["components"]["dqi"]["score"] > receipt["comparison"]["current_dqi_gate"]
    assert receipt["comparison"]["projected_all_components"] < receipt["comparison"]["exp132_score"]
    assert receipt["comparison"]["projected_dqi_only"] < receipt["comparison"]["exp132_score"]
