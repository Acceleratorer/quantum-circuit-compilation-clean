"""Cheap, source-owned screens for the remaining DQI leads.

This module deliberately prices only claims that can be supported from the
current generator and the recorded experiment ledger.  It never builds a
large circuit or submits to Kaggle.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path


REQUIRED_GATE_T = 57_861
SCAN_POINTS = 4_095
SKIPPED_POINTS = 70
SCAN_CELL_T = 11


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def source_hashes(root: Path) -> dict[str, str]:
    names = (
        "src/dqi/pro_q2_897/final_decoder/decode.py",
        "src/dqi/pro_q2_897/exp/scan/scan.py",
        "src/dqi/pro_q2_897/exp/jet24/pro_jet.py",
        "src/dqi/pro_q2_897/exp/arithmetic/field.py",
    )
    return {name: sha256(root / name) for name in names}


def screen(root: Path) -> dict[str, object]:
    full_scan_t = SCAN_POINTS * SCAN_CELL_T
    active_scan_t = (SCAN_POINTS - SKIPPED_POINTS) * SCAN_CELL_T
    # The current final decoder uses the specialized 190/209 local inverse
    # pair.  It has no runtime call to field.inverse(n=24), whose generic cost
    # is 192T.  The next two rows are deliberately generous counterfactuals.
    local_forward_calls = 17
    local_reverse_calls = 17
    generic_i24_saving_each = 192 - 170
    generic_i24_upper_t = (local_forward_calls + local_reverse_calls) * generic_i24_saving_each
    specialized_pair_upper_t = (
        local_forward_calls * (190 - 170)
        + local_reverse_calls * (209 - 170)
    )
    # Ordinary external nodes invoke the 269T jet forward 56 times.  Even
    # charging every such call a fictitious 22T saving stays far below gate.
    jet_forward_calls = sum(2 * gi for gi in range(8))
    jet_reverse_calls = jet_forward_calls
    wild_all_inverse_upper_t = (
        local_forward_calls + local_reverse_calls + jet_forward_calls + jet_reverse_calls
    ) * generic_i24_saving_each

    return {
        "experiment": "exp-115",
        "status": "CLOSED_NO_GO_QUANTITATIVE_SCREEN",
        "gate": {
            "required_reduction_t": REQUIRED_GATE_T,
            "baseline_mean_t": 359_300.734,
        },
        "source_hashes": source_hashes(root),
        "h065": {
            "generic_i24_cost_t": 192,
            "proposed_i24_cost_t": 170,
            "generic_runtime_i24_call_sites": 0,
            "specialized_local_forward_calls": local_forward_calls,
            "specialized_local_reverse_calls": local_reverse_calls,
            "jet_forward_calls": jet_forward_calls,
            "jet_reverse_calls": jet_reverse_calls,
            "generic_i24_upper_bound_t": generic_i24_upper_t,
            "specialized_pair_upper_bound_t": specialized_pair_upper_t,
            "wild_all_inverse_upper_bound_t": wild_all_inverse_upper_t,
            "wild_upper_bound_fraction_of_gate": wild_all_inverse_upper_t / REQUIRED_GATE_T,
            "decision": "not_admissible",
            "reason": "The eligible path uses specialized 190/209 and 269T kernels; even a fictitious 22T credit on every counted inverse call is below the gate.",
        },
        "h139_h158": {
            "scan_points": SCAN_POINTS,
            "skipped_points": SKIPPED_POINTS,
            "active_points": SCAN_POINTS - SKIPPED_POINTS,
            "scan_cell_t": SCAN_CELL_T,
            "full_scan_t": full_scan_t,
            "measured_skip_scan_t": active_scan_t,
            "residual_gate_deficit_if_scan_free_t": REQUIRED_GATE_T - active_scan_t,
            "h139_best_known_and": 34,
            "h139_best_known_delta_t": 19_961,
            "h158_break_even_and_per_cell": 29.04,
            "decision": "not_admissible_alone",
            "reason": "Eliminating the entire 4,025-cell scan saves at most 44,275T, still 13,586T short of the required gate reduction.",
        },
        "h195": {
            "scope": "final two words u,v in final_decoder.synthesize/tail_inplace",
            "value_model": False,
            "source_owned_port": False,
            "measured_build": False,
            "decision": "unpriced_not_admissible",
            "reason": "The rational-place mechanism has no source-owned value contract or cleanup schedule, so no credible T estimate exists.",
        },
        "decision": "CLOSED_NO_GO_QUANTITATIVE_SCREEN",
        "submission": False,
        "full_build": False,
    }


def main() -> None:
    import argparse

    parser = argparse.ArgumentParser()
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    result = screen(args.root.resolve())
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
