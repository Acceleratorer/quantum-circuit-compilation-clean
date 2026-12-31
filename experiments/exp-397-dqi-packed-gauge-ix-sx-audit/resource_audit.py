"""Reproduce the documented #271 ix/sx sensitivity and local width screen."""
from __future__ import annotations

import json
from pathlib import Path


GATE_T = 217_126.0
PHASE_MEAN_T = 75_816.714
MULADD_CCX_PER_DIRECTION = 54_390
IX_PER_DIRECTION = 153
SX_PER_DIRECTION = 85

LOCAL_INVERSE_T = 66
LOCAL_INVERSE_ERASURE_T = 45
LOCAL_PRODUCT_T = 42

NOMINAL_Q = 899
LOCAL_INVERSE_EXTRA_ANCILLA = 7
LOCAL_INVERSE_FRESH_OUTPUT_AND_ANCILLA = 19
LOCAL_INVERSE_ERASE_EXTRA = 31


def build_result() -> dict[str, object]:
    prefix_budget = GATE_T - PHASE_MEAN_T
    roundtrip_muladd = 2 * MULADD_CCX_PER_DIRECTION

    optimistic_extra = 2 * (
        IX_PER_DIRECTION * LOCAL_INVERSE_T + SX_PER_DIRECTION * LOCAL_PRODUCT_T
    )
    clean_inverse_extra = 2 * (
        IX_PER_DIRECTION
        * (LOCAL_INVERSE_T + LOCAL_INVERSE_ERASURE_T)
        + SX_PER_DIRECTION * LOCAL_PRODUCT_T
    )

    optimistic_total = PHASE_MEAN_T + roundtrip_muladd + optimistic_extra
    clean_inverse_total = PHASE_MEAN_T + roundtrip_muladd + clean_inverse_extra

    assert prefix_budget == 141_309.286
    assert roundtrip_muladd == 108_780
    assert optimistic_extra == 27_336
    assert clean_inverse_extra == 41_106

    return {
        "experiment": "exp-397",
        "status": "PUBLIC_SOURCE_INCOMPLETE_DIRECT_LOCAL_LOWERING_BLOCKED",
        "upstream": {
            "repo": "https://github.com/corcondor/gvqcc",
            "branch": "research/dqi269-packed-gauge-toeplitz-20261128",
            "head_commit": "60827268ff1bf5c02800cbda14688342a70a62aa",
            "result_source_path": "research/dqi266_gap_independent_schur/PACKED_GAUGE_RESULTS.md",
            "relevant_code_paths": [
                "research/dqi_cutoff18_strict/GapIndependentSchur.lean",
                "research/dqi_cutoff18_strict/SchurGauge.lean",
            ],
            "operation_lowering_source_present": False,
            "source_note": "The result file says complete Python source was delivered separately in a research-conversation ZIP; the public branch contains the word-level report and Lean proofs, not the ix/sx lowering.",
        },
        "documented_schedule": {
            "ix_per_direction": IX_PER_DIRECTION,
            "sx_per_direction": SX_PER_DIRECTION,
            "lowered_muladd_ccx_per_direction": MULADD_CCX_PER_DIRECTION,
            "two_direction_muladd_ccx": roundtrip_muladd,
            "nominal_bits": "840 + 12 + 12 + 35 = 899",
            "nominal_bits_exclude": ["coherent dispatch", "scale workspace"],
        },
        "t_sensitivity": {
            "gate_mean_t_at_q900": GATE_T,
            "phase_mean_t": PHASE_MEAN_T,
            "remaining_for_both_prefix_directions_t": prefix_budget,
            "optimistic_mapping": {
                "assumption": "Each ix is a 66T field inverse and each sx is a 42T product; ignores controls and any inverse cleanup.",
                "roundtrip_ix_sx_t": optimistic_extra,
                "phase_plus_lowered_muladd_plus_ix_sx_t": round(optimistic_total, 3),
                "headroom_t": round(GATE_T - optimistic_total, 3),
                "interpretation": "Arithmetic could fit, but only with 5,193.286T left for every omitted controlled operation and cleanup.",
            },
            "local_clean_helper_mapping": {
                "assumption": "Each ix uses the measured 66T inverse plus the measured 45T phase-aware erasure; each sx uses a 42T product.",
                "roundtrip_ix_sx_t": clean_inverse_extra,
                "phase_plus_lowered_muladd_plus_ix_sx_t": round(clean_inverse_total, 3),
                "over_gate_t": round(clean_inverse_total - GATE_T, 3),
                "interpretation": "This direct local clean-helper mapping misses before any extra quantum-control, dispatch, or cleanup cost.",
            },
            "caveat": "The public branch does not define ix/sx at gate level. These models also compare reported CCX counts with mean-T estimates, so they are planning screens, not a #271 circuit cost or universal lower bound.",
        },
        "q_screen": {
            "nominal_q": NOMINAL_Q,
            "cap": 900,
            "local_out_of_place_inverse": {
                "measured_t": LOCAL_INVERSE_T,
                "extra_ancillas_after_input_and_preallocated_output": LOCAL_INVERSE_EXTRA_ANCILLA,
                "q_if_output_slot_is_already_in_nominal_state": NOMINAL_Q + LOCAL_INVERSE_EXTRA_ANCILLA,
                "q_if_output_and_ancillas_are_new": NOMINAL_Q + LOCAL_INVERSE_FRESH_OUTPUT_AND_ANCILLA,
            },
            "local_inverse_compute_and_erase": {
                "measured_t": LOCAL_INVERSE_T + LOCAL_INVERSE_ERASURE_T,
                "extra_qubits_after_one_live_input": LOCAL_INVERSE_ERASE_EXTRA,
                "q_if_output_slot_is_already_in_nominal_state": NOMINAL_Q
                + LOCAL_INVERSE_ERASE_EXTRA
                - 12,
                "q_if_all_reported_extra_qubits_are_new": NOMINAL_Q + LOCAL_INVERSE_ERASE_EXTRA,
            },
            "direct_local_primitive_result": "Even with an existing 12-bit output slot, one measured out-of-place inverse adds 7 scratch qubits: Q=906. The straightforward local inverse block therefore exceeds Q=900.",
            "caveat": "This blocks direct use of the measured local helper, not a purpose-built in-place inverse or a different schedule. The 899-bit #271 count itself excludes scale workspace and coherent dispatch.",
        },
        "conclusion": "The ix/sx cost may fit only under an optimistic mapping with about 5.2kT left for omitted work. The directly reusable local inverse helper fails Q=900, and its clean compute/erase mapping pushes the T subtotal above the gate. Since the public #271 branch omits the actual lowering, neither feasibility nor a universal impossibility is established.",
    }


def main() -> None:
    result = build_result()
    output = Path(__file__).with_name("result.json")
    output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
