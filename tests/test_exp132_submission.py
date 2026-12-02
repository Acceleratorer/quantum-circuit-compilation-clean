import json
from pathlib import Path


ROOT = Path(__file__).parents[1]


def test_exp132_receipt_matches_kaggle_result():
    receipt = json.loads(
        (ROOT / "evals/2026-12-02-exp132-public-frontier-submission.json").read_text()
    )
    assert receipt["submission"]["ref"] == 59247233
    assert receipt["submission"]["status"] == "SubmissionStatus.COMPLETE"
    assert receipt["submission"]["public_score"] == 33.40543
    assert receipt["leaderboard"]["rank_1_score"] == 35.16799
    assert receipt["provenance"] == "public Kaggle artifact lineage; not source-owned"
