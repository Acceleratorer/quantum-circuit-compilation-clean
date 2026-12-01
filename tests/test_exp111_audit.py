"""Receipt assertions for the exp-111 public frontier audit."""
from __future__ import annotations

import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def main() -> None:
    receipt = json.loads(
        (ROOT / "experiments/exp-111/receipt.json").read_text(encoding="utf-8")
    )
    assert receipt["experiment"] == "exp-111"
    assert receipt["leaderboard"]["rank_1_score"] == 35.08412
    assert receipt["leaderboard"]["our_submission_score"] == 33.40290
    assert receipt["downloaded_notebooks_executed"] is False
    assert receipt["compiled_public_circuits_used"] is False
    assert receipt["submission_launched"] is False
    assert receipt["dqi_gate"]["required_native_t_reduction"] == 57861
    print("exp-111 audit: PASS")


if __name__ == "__main__":
    main()
