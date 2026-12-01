"""Admission checks for the integration v6/v7 source-model audit."""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def main() -> None:
    receipt = json.loads((ROOT / "experiments/exp-113/receipt.json").read_text(encoding="utf-8"))
    assert receipt["status"] == "CLOSED_NO_GO_SOURCE_GATE"
    base = receipt["baseline"]["native_mean_t"]
    assert receipt["directions"]["integration_v6"]["source_mean_t"] > base
    assert receipt["directions"]["integration_v7"]["source_mean_t"] > base
    assert receipt["directions"]["integration_v6"]["native_jobs_launched"] == 0
    assert receipt["directions"]["integration_v7"]["native_jobs_launched"] == 0
    assert receipt["directions"]["integration_v6"]["fresh_official_salts"] == 0
    assert receipt["proxy"]["v6_gap_above_gate"] > 0
    assert receipt["proxy"]["v7_gap_above_gate"] > 0
    assert receipt["decision"] == "CLOSED_NO_GO_SOURCE_GATE"
    print("exp-113 integration audit: PASS")


if __name__ == "__main__":
    main()
