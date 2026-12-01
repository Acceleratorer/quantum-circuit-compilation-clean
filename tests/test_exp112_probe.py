"""Receipt-level checks for the exp-112 paired ABI probe."""
from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PROBE = ROOT / "module/exp-112/paired_forward_return_probe.py"
SPEC = importlib.util.spec_from_file_location("exp112_probe", PROBE)
assert SPEC and SPEC.loader
MODULE = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = MODULE
SPEC.loader.exec_module(MODULE)


def main() -> None:
    result = MODULE.run()
    receipt = json.loads((ROOT / "experiments/exp-112/receipt.json").read_text(encoding="utf-8"))
    assert result["state_count"] == 16
    assert result["current_patch_semantic_failures"] == 1
    assert result["complete_semantic_failures"] == 0
    assert result["complete_round_trip_failures"] == 0
    assert result["phase_debt_repaid"] is True
    assert result["scratch_repaid"] is True
    assert receipt["decision"] == "CLOSED_NO_GO_FULL_BUILD"
    assert receipt["resource"]["four_blocks_two_directions_t"] == 1104
    assert receipt["resource"]["fraction_of_required_reduction"] < 0.02
    print("exp-112 probe: PASS")


if __name__ == "__main__":
    main()
