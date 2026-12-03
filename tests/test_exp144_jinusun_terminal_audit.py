import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def test_exp144_is_closed_by_dqi_gate():
    receipt = json.loads(
        (ROOT / "evals/2026-12-03-exp144-jinusun-terminal-audit.json").read_text(
            encoding="utf-8"
        )
    )
    assert receipt["status"] == "closed_no_go_dqi_gate"
    assert receipt["verifiers"]["dqi"]["status"] == "PASS"
    assert receipt["verifiers"]["dqi"]["score"] > receipt["derived_source_owned_dqi_tie_gate"]
    assert receipt["verifiers"]["dqi"]["value_errors"] == 1
    assert receipt["provenance"]["source_owned_dqi_rebuild"] is False
    assert "Do not submit" in receipt["decision"]
