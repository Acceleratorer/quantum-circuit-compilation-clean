import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def test_exp147_has_no_gate_candidate():
    receipt = json.loads(
        (ROOT / "evals/2026-12-03-exp147-source-dqi-screen.json").read_text(
            encoding="utf-8"
        )
    )
    assert receipt["status"] == "closed_no_go_resource_gate"
    assert receipt["large_archive_downloaded"] is False
    assert receipt["submission_made"] is False
    dmitrii = next(x for x in receipt["screened"] if x["kernel"].startswith("dmitriigluzdov/"))
    assert dmitrii["mean_toffoli_approx"] > receipt["derived_source_owned_dqi_mean_toffoli_gate"]
    assert "No screened lead" in receipt["decision"]
