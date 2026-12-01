"""Receipt and resource assertions for exp-110."""
from __future__ import annotations
import json
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]

def main() -> None:
    receipt = json.loads((ROOT / "experiments/exp-110/receipt.json").read_text(encoding="utf-8"))
    evaluation = json.loads((ROOT / "evals/2026-12-02-exp110-paired-abi-screen.json").read_text(encoding="utf-8"))
    assert receipt["experiment"] == "exp-110"
    assert receipt["status"] == "CLOSED_NO_GO_FULL_BUILD"
    assert evaluation["screen"]["submission"] is False
    assert evaluation["screen"]["full_build"] == "not_run"
    assert receipt["documented_resource"]["generous_direct_credit_t"] == 64
    assert receipt["documented_resource"]["fraction_of_required_reduction"] < 0.002
    assert len(receipt["files"]["dqi_zn_pdl2.py"]["sha256"]) == 64
    assert len(receipt["files"]["dqi_z2_pdr.py"]["sha256"]) == 64
    assert len(receipt["files"]["dqi_int_pdrfix.py"]["sha256"]) == 64
    print("exp-110 screen: PASS")

if __name__ == "__main__":
    main()
