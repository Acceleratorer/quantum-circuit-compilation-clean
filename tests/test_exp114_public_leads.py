"""Checks for the December public lead refresh."""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def main() -> None:
    r = json.loads((ROOT / "experiments/exp-114/receipt.json").read_text(encoding="utf-8"))
    assert r["status"] == "CLOSED_NO_GO_PROVENANCE_AND_SCORE_GATE"
    assert r["leaderboard"]["rank_1_score"] == 35.08412
    assert r["leads"]["junmiaotiao_qcc_portfolio_assembly"]["eligible_source_owned"] is False
    assert r["leads"]["atakan_qcc_cost_surface"]["dqi"] > 300_000_000_000
    assert r["leads"]["atakan_qcc_cost_surface"]["value_errors"] == 1
    assert r["leads"]["varianceofx_36q_chemistry_refit"]["dqi_breakthrough"] is False
    assert r["leads"]["goodpjw_v30_gate"]["available_t"] == 13108.0
    assert r["invariants"][-1] == "no submission launched"
    print("exp-114 public lead refresh: PASS")


if __name__ == "__main__":
    main()
