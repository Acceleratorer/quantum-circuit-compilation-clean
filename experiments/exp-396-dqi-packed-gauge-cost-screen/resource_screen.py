"""Reproduce arithmetic gates for packed DQI word schedules.

This is a deterministic resource screen, not a circuit builder or verifier.
"""
from __future__ import annotations

import json
from pathlib import Path


GATE_MEAN_T = 217_126.0
HALF_BEZOUT_PHASE_MEAN_T = 75_816.714
GF12_PRODUCT_T = 42

PACKED_FROBENIUS_PRODUCTS = 335_225
PACKED_ORDINARY_PRODUCTS = 73_185

GAUGE_MULXOR_PER_DIRECTION = 54_390
GAUGE_INVERSE_SCALES_PER_DIRECTION = 153
GAUGE_SCALES_PER_DIRECTION = 85


def build_result() -> dict[str, object]:
    prefix_budget = GATE_MEAN_T - HALF_BEZOUT_PHASE_MEAN_T
    packed_products = PACKED_FROBENIUS_PRODUCTS + PACKED_ORDINARY_PRODUCTS
    packed_proxy_t = packed_products * GF12_PRODUCT_T
    gauge_roundtrip_mulxor = 2 * GAUGE_MULXOR_PER_DIRECTION

    assert packed_products == 408_410
    assert packed_proxy_t == 17_153_220
    assert gauge_roundtrip_mulxor == 108_780

    return {
        "experiment": "exp-396",
        "status": "RESOURCE_SCREEN_ONLY_NO_NATIVE_DQI_SCHEDULE",
        "field": "GF(2^12), local clean product primitive = 42 paid Toffolis",
        "gate_model": {
            "score_equivalent_dqi_gate_mean_t_at_q900": GATE_MEAN_T,
            "half_bezout_phase_component_mean_t": HALF_BEZOUT_PHASE_MEAN_T,
            "remaining_for_both_prefix_directions_mean_t": prefix_budget,
            "equal_share_per_prefix_direction_mean_t": prefix_budget / 2,
            "caveat": "Planning arithmetic only: the phase mean came from 406 balanced diagnostics, not the official panel, and the score gate is a DQI-only estimate with other components held fixed.",
        },
        "pr248_literal_packed_schedule": {
            "frobenius_products": PACKED_FROBENIUS_PRODUCTS,
            "ordinary_products": PACKED_ORDINARY_PRODUCTS,
            "total_word_products_before_quantum_controls": packed_products,
            "42t_product_equivalent": packed_proxy_t,
            "ratio_to_full_dqi_gate": packed_proxy_t / GATE_MEAN_T,
            "required_reduction_to_reach_gate": 1 - GATE_MEAN_T / packed_proxy_t,
            "decision": "Reject the literal schedule as a competitive lead under the local 42T/product screen.",
            "caveat": "This is a primitive-equivalent resource screen, not a formal lower bound or a native KMB measurement. Quantum controls and other circuit costs are not included.",
        },
        "pr271_packed_gauge_toeplitz_followup": {
            "unit_gap_degree17_nonlinear_words": {
                "previous": 4_178,
                "reduced": 1_516,
                "mulxor": 1_278,
                "inverse_scales_unlowered_per_direction": GAUGE_INVERSE_SCALES_PER_DIRECTION,
                "scales_unlowered_per_direction": GAUGE_SCALES_PER_DIRECTION,
            },
            "synthetic_weighted_dn_mean_nonlinear_words": 1_533.0,
            "reported_lowered_muladd_ccx_per_direction": GAUGE_MULXOR_PER_DIRECTION,
            "reported_two_direction_lowered_muladd_ccx": gauge_roundtrip_mulxor,
            "phase_plus_lowered_muladd_two_direction_t": round(
                HALF_BEZOUT_PHASE_MEAN_T + gauge_roundtrip_mulxor, 3
            ),
            "remaining_gate_budget_for_all_unlowered_work": round(
                prefix_budget - gauge_roundtrip_mulxor, 3
            ),
            "decision": "Keep as a research lead; the reported subset fits the arithmetic envelope, but no complete schedule or score is established.",
            "unresolved": [
                "lowering the inverse-scale and scale operations",
                "quantum-controlled dispatch and coherent history selection",
                "physical workspace and Q<=900 proof",
                "invalid-input identity extension, D restoration, and complete prefix ABI",
                "full native KMB measurement and official-panel mean T",
            ],
            "caveat": "The CCX subset is not a full circuit cost. Comparing it with a mean-T envelope is only an optimistic planning screen.",
        },
        "local_evidence": {
            "existing_degree_one_two_payload_toy": "exp-394; correctness only, no degree-17 scaling result",
            "local_degree17_packed_gauge_source": False,
            "native_build_or_official_verifier_run": False,
            "submission_made": False,
        },
        "conclusion": "The #248 packed tape is screened out. The #271 word-level reduction is not screened out by its reported mul-add subset, but the local repository has no implementation and the unresolved work has only 32,529.286 T of optimistic budget. No Top-1 or full-DQI claim follows.",
    }


def main() -> None:
    result = build_result()
    output = Path(__file__).with_name("result.json")
    output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
