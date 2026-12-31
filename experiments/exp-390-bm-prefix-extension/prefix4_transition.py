"""Check four-symbol history-code continuation and a BM-state counterexample."""
from __future__ import annotations

import importlib.util
import itertools
import json
import random
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
BM_MODEL = ROOT / "experiments/exp-045/bm_state_model.py"
RECEIPT = ROOT / "evals/2026-12-31-exp390-bm-prefix-extension.json"

SPEC = importlib.util.spec_from_file_location("exp045_bm_state_model", BM_MODEL)
assert SPEC and SPEC.loader
bm = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = bm
SPEC.loader.exec_module(bm)


def encode_prefix4(prefix: tuple[int, int, int, int], field) -> tuple[int, int, int, int]:
    """Use exp-379's reversible pair code and retain S2,S3 verbatim."""
    s0, s1, s2, s3 = prefix
    ratio = s1 if s0 == 0 else field.mul(s1, field.inv(s0))
    return s0, ratio, s2, s3


def decode_prefix4(code: tuple[int, int, int, int], field) -> tuple[int, int, int, int]:
    s0, ratio, s2, s3 = code
    s1 = ratio if s0 == 0 else field.mul(s0, ratio)
    return s0, s1, s2, s3


def project_without_backup(state):
    return state.c_coefficients, state.linear_complexity, state.shift, state.last_discrepancy


def check_history_code(field, prefixes: list[tuple[int, int, int, int, int]]) -> None:
    for prefix5 in prefixes:
        code4 = encode_prefix4(prefix5[:4], field)
        assert decode_prefix4(code4, field) == prefix5[:4]
        # Appending the next live syndrome preserves all history needed to
        # recompute the full BM transition from the code.
        recovered5 = (*decode_prefix4(code4, field), prefix5[4])
        assert recovered5 == prefix5
        assert bm.bm_prefix_states(recovered5, field)[-1] == bm.bm_prefix_states(prefix5, field)[-1]


def main() -> None:
    gf4 = bm.GF2Field(2, 0b111)
    gf4_prefixes = list(itertools.product(range(gf4.order), repeat=5))
    check_history_code(gf4, gf4_prefixes)

    gf2_12 = bm.GF2Field(12, 0x1053)
    rng = random.Random(3902026)
    gf2_12_prefixes = [
        tuple(rng.randrange(gf2_12.order) for _ in range(5)) for _ in range(256)
    ]
    gf2_12_prefixes.extend(
        [
            (0, 0, 0, 0, 0),
            (0, 0, 0, 1, 0),
            (1, 0, 1, 1, 0),
            (1, 1, 0, 1, 0),
            (4095, 4095, 4095, 4095, 4095),
        ]
    )
    check_history_code(gf2_12, gf2_12_prefixes)

    prefix_a = (1, 0, 1, 1)
    prefix_b = (1, 1, 0, 1)
    state_a = bm.bm_prefix_states(prefix_a, gf2_12)[-1]
    state_b = bm.bm_prefix_states(prefix_b, gf2_12)[-1]
    next_a = bm.bm_prefix_states((*prefix_a, 0), gf2_12)[-1]
    next_b = bm.bm_prefix_states((*prefix_b, 0), gf2_12)[-1]
    assert project_without_backup(state_a) == project_without_backup(state_b)
    assert state_a.backup_coefficients != state_b.backup_coefficients
    assert next_a != next_b

    # Direct discrepancy values for the common next symbol S4=0.
    discrepancy_a = 0 ^ gf2_12.mul(state_a.c_coefficients[0], prefix_a[3]) ^ gf2_12.mul(
        state_a.c_coefficients[1], prefix_a[2]
    )
    discrepancy_b = 0 ^ gf2_12.mul(state_b.c_coefficients[0], prefix_b[3]) ^ gf2_12.mul(
        state_b.c_coefficients[1], prefix_b[2]
    )
    assert (discrepancy_a, discrepancy_b) == (0, 1)

    history_code_qubits = 840 + 38  # exp-379: Q=86 for 48 input bits.
    separate_state_qubits = 840 + 78  # exp-375's non-overwriting layout.
    conditional_inplace_state_qubits = 840 - 48 + 78
    assert history_code_qubits == 878
    assert separate_state_qubits == 918
    assert conditional_inplace_state_qubits == 870

    receipt = {
        "experiment": "exp-390",
        "status": "PARTIAL_STATE_REJECTED_FULL_STATE_OPEN",
        "scope": "four-symbol prefix history-code transition and exact counterexample to dropping B from the BM state; no four-symbol BM-state compressor or circuit",
        "history_code": {
            "code": "(S0, S1/S0, S2, S3) when S0!=0; (0, S1, S2, S3) when S0=0",
            "inverse": "(a, a*r, t, u) when a!=0; (0, r, t, u) when a=0",
            "proof": "The pair multiplier is nonzero in both branches; decode_prefix4 is the exact inverse. Appending S4 therefore preserves the full five-symbol history and permits the BM model to recompute the next state.",
            "gf4_exhaustive_five_symbol_transitions": len(gf4_prefixes),
            "gf2_12_deterministic_five_symbol_transitions": len(gf2_12_prefixes),
            "roundtrip_and_recomputed_transition_checks_pass": True,
            "resource_context": {
                "full_70_symbol_bank_qubits": 840,
                "exp379_four_word_codec_Q": 86,
                "codec_workspace_qubits": 38,
                "history_code_peak_Q_in_full_bank": history_code_qubits,
                "cap": 900,
                "headroom": 900 - history_code_qubits,
                "interpretation": "This is an invertible history code, not a stored BM state; the Q count does not establish a Toffoli saving or a cheap BM transition.",
            },
        },
        "counterexample": {
            "field": "GF(2^12), polynomial modulus 0x1053",
            "prefix_a": list(prefix_a),
            "prefix_b": list(prefix_b),
            "shared_projection_without_backup": {
                "C": list(state_a.c_coefficients),
                "L": state_a.linear_complexity,
                "shift": state_a.shift,
                "last_discrepancy": state_a.last_discrepancy,
            },
            "backup_a": list(state_a.backup_coefficients),
            "backup_b": list(state_b.backup_coefficients),
            "common_next_symbol_S4": 0,
            "next_discrepancies": [discrepancy_a, discrepancy_b],
            "next_states": [
                {
                    "C": list(next_a.c_coefficients),
                    "B": list(next_a.backup_coefficients),
                    "L": next_a.linear_complexity,
                    "shift": next_a.shift,
                    "last_discrepancy": next_a.last_discrepancy,
                },
                {
                    "C": list(next_b.c_coefficients),
                    "B": list(next_b.backup_coefficients),
                    "L": next_b.linear_complexity,
                    "shift": next_b.shift,
                    "last_discrepancy": next_b.last_discrepancy,
                },
            ],
            "conclusion": "C,L,shift,last-discrepancy without B is not continuation-sufficient once raw history is discarded.",
        },
        "full_state_resource_bounds": {
            "complete_state_bits": 78,
            "separate_output_floor_Q": separate_state_qubits,
            "separate_output_over_cap": separate_state_qubits - 900,
            "conditional_inplace_floor_Q_if_prefix_state_map_is_injective": conditional_inplace_state_qubits,
            "conditional_inplace_headroom_before_arithmetic_workspace": 900 - conditional_inplace_state_qubits,
            "full_field_injectivity_proven": False,
            "full_field_injectivity_context": "exp-379 has exhaustive GF(4) length-four injectivity and 256 deterministic GF(2^12) samples only",
            "conclusion": "The 918-qubit separate-output floor is not a universal lower bound if the 48 consumed input bits can be overwritten injectively. The conditional 870-qubit floor leaves only 30 workspace qubits, and no such four-symbol state encoder has been constructed or proven injective over GF(2^12).",
        },
        "decision": "Reject the B-free partial projection as a continuation state. The known 48-bit history code fits the cap but does not demonstrate a compact BM-state transition or a score-changing gate reduction. The full 78-bit state remains open under a conditional in-place floor of 870 qubits.",
    }
    RECEIPT.parent.mkdir(parents=True, exist_ok=True)
    RECEIPT.write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(receipt, indent=2))


if __name__ == "__main__":
    main()
