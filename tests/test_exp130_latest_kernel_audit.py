import json
from pathlib import Path


ROOT = Path(__file__).parents[1]


def test_exp130_closes_without_submission_or_new_component():
    receipt = json.loads((ROOT / "evals/2026-12-02-exp130-latest-kernel-audit.json").read_text())
    assert receipt["status"] == "closed_no_go_no_new_component"
    assert receipt["submission"] is False
    assert all(not item["new_source_owned_component"] for item in receipt["kernels"].values())
    assert receipt["leaderboard"]["best_public"] == 33.40543
