import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def test_exp145_identifies_chemistry_only_frontier():
    receipt = json.loads(
        (ROOT / "evals/2026-12-03-exp145-goodpjw-62335-audit.json").read_text(
            encoding="utf-8"
        )
    )
    assert receipt["status"] == "closed_no_go_dqi_gate"
    assert receipt["provenance"]["new_dqi_hash"] is False
    assert receipt["components"]["dqi"]["score"] > receipt["derived_source_owned_dqi_tie_gate"]
    assert receipt["components"]["dqi"]["value_errors"] == 1
    assert "Do not submit" in receipt["decision"]
