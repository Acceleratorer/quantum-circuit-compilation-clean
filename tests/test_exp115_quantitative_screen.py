"""Receipt and arithmetic checks for exp-115."""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def main() -> None:
    receipt = json.loads((ROOT / "experiments/exp-115/receipt.json").read_text(encoding="utf-8"))
    evaluation = json.loads((ROOT / "evals/2026-12-02-exp115-quantitative-screen.json").read_text(encoding="utf-8"))
    assert receipt["status"] == "CLOSED_NO_GO_QUANTITATIVE_SCREEN"
    assert len(receipt["source_hashes"]) == 4
    assert receipt["h065"]["generic_runtime_i24_call_sites"] == 0
    assert receipt["h065"]["wild_all_inverse_upper_bound_t"] == 3212
    assert receipt["h065"]["wild_all_inverse_upper_bound_t"] < receipt["required_reduction_t"]
    assert receipt["h139_h158"]["measured_skip_scan_t"] == 4025 * 11
    assert receipt["h139_h158"]["residual_gate_deficit_if_scan_free_t"] == 57861 - 44275
    assert receipt["h195"]["value_model"] is False
    assert evaluation["full_build"] is False
    assert evaluation["submission"] is False
    print("exp-115 quantitative screen: PASS")


if __name__ == "__main__":
    main()
