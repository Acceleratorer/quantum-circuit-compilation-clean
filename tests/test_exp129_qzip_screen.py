from __future__ import annotations
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_exp129_qzip_screen_receipt():
    r = json.loads((ROOT / "evals/2026-12-02-exp129-qzip-screen.json").read_text(encoding="utf-8"))
    assert r["status"] == "closed_no_go_score_gate"
    assert r["frontier"]["best_public_score"] == 33.40543
    assert r["frontier"]["rank1_score"] == 35.08412
    assert r["chemistry"]["chem_j4"]["status"] == "PASS"
    assert r["chemistry"]["chem_rustad_mm"]["status"] == "PASS"
    assert r["kirill_smoke"]["dqi"]["status"] == "PASS"
    assert r["kirill_smoke"]["dqi"]["num_qubits"] == 1818
    assert r["gate"]["decision"] == "no_submission"
    assert r["gate"]["dqi_lower_bound_ratio_to_frontier"] > 6


if __name__ == "__main__":
    test_exp129_qzip_screen_receipt()
    print("exp-129 qzip screen: PASS")
