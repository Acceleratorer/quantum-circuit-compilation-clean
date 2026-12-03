import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def test_exp149_stays_closed_above_gate():
    receipt = json.loads(
        (ROOT / "evals/2026-12-03-exp149-jackvd-refresh.json").read_text(
            encoding="utf-8"
        )
    )
    assert receipt["status"] == "closed_no_go_source_gate"
    assert receipt["candidate"]["default_cost"] > receipt["live_gate"]["dqi_cost"]
    assert receipt["large_archive_downloaded"] is False
    assert receipt["build_launched"] is False
    assert receipt["submission_made"] is False
