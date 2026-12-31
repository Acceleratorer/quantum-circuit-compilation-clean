"""Classical packing and qubit-floor check for the complete four-symbol BM state."""
from __future__ import annotations

import importlib.util
import itertools
import json
import random
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
BM_MODEL = ROOT / "experiments/exp-045/bm_state_model.py"
RECEIPT = ROOT / "evals/2026-12-31-exp375-dqi-prefix-four-complete-state.json"

SPEC = importlib.util.spec_from_file_location("exp045_bm_state_model", BM_MODEL)
assert SPEC and SPEC.loader
bm = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = bm
SPEC.loader.exec_module(bm)
FIELD = bm.GF2Field(12, 0x1053)

C_WORDS = 4
B_WORDS = 1
L_BITS = 3
SHIFT_MINUS_ONE_BITS = 3
LAST_DISCREPANCY_BITS = 12
STATE_BITS = 12 * (C_WORDS + B_WORDS) + L_BITS + SHIFT_MINUS_ONE_BITS + LAST_DISCREPANCY_BITS
INPUT_BITS = 70 * 12
Q_CAP = 900


def fields_from_state(state) -> tuple[tuple[int, ...], tuple[int, ...], int, int, int]:
    if len(state.c_coefficients) > C_WORDS or len(state.backup_coefficients) > B_WORDS:
        raise AssertionError("four-symbol BM coefficient bound exceeded")
    if not 0 <= state.linear_complexity < (1 << L_BITS):
        raise AssertionError("L does not fit its packed width")
    if not 1 <= state.shift <= (1 << SHIFT_MINUS_ONE_BITS):
        raise AssertionError("shift does not fit shift-minus-one encoding")
    if not 0 < state.last_discrepancy < FIELD.order:
        raise AssertionError("last discrepancy must be a nonzero field word")
    c = tuple(state.c_coefficients) + (0,) * (C_WORDS - len(state.c_coefficients))
    backup = tuple(state.backup_coefficients) + (0,) * (B_WORDS - len(state.backup_coefficients))
    return c, backup, state.linear_complexity, state.shift - 1, state.last_discrepancy


def encode(fields: tuple[tuple[int, ...], tuple[int, ...], int, int, int]) -> tuple[int, ...]:
    c, backup, linear_complexity, shift_minus_one, last_discrepancy = fields
    words = (*c, *backup, last_discrepancy)
    bits = tuple((word >> bit) & 1 for word in words for bit in range(12))
    scalars = tuple((value >> bit) & 1 for value, width in ((linear_complexity, L_BITS), (shift_minus_one, SHIFT_MINUS_ONE_BITS)) for bit in range(width))
    return (*bits[:12 * (C_WORDS + B_WORDS)], *scalars, *bits[12 * (C_WORDS + B_WORDS) :])


def decode(bits: tuple[int, ...]):
    if len(bits) != STATE_BITS or any(bit not in (0, 1) for bit in bits):
        raise ValueError("invalid packed state bit string")
    offset = 0

    def take_word() -> int:
        nonlocal offset
        value = sum(bits[offset + bit] << bit for bit in range(12))
        offset += 12
        return value

    c = [take_word() for _ in range(C_WORDS)]
    backup = [take_word() for _ in range(B_WORDS)]
    linear_complexity = sum(bits[offset + bit] << bit for bit in range(L_BITS))
    offset += L_BITS
    shift = 1 + sum(bits[offset + bit] << bit for bit in range(SHIFT_MINUS_ONE_BITS))
    offset += SHIFT_MINUS_ONE_BITS
    last_discrepancy = take_word()
    while c and c[-1] == 0:
        c.pop()
    while backup and backup[-1] == 0:
        backup.pop()
    return tuple(c), tuple(backup), linear_complexity, shift, last_discrepancy


def main() -> None:
    rng = random.Random(3752026)
    prefixes = [
        (0, 0, 0, 0),
        (0, 0, 0, 1),
        (0, 0, 1, 0),
        (0, 0, 4095, 0),
        (0, 1, 0, 0),
        (0, 1, 1, 0),
        (1, 0, 0, 0),
        (1, 1, 0, 0),
        (1, 1, 0, 1),
        (1, 1, 1, 0),
        (4095, 0, 0, 1),
        (4095, 4095, 4095, 4095),
    ]
    prefixes.extend(tuple(rng.randrange(FIELD.order) for _ in range(4)) for _ in range(52))

    max_c_words = 0
    max_backup_words = 0
    for prefix in prefixes:
        state = bm.bm_prefix_states(prefix, FIELD)[-1]
        expected = (state.c_coefficients, state.backup_coefficients, state.linear_complexity, state.shift, state.last_discrepancy)
        packed = encode(fields_from_state(state))
        assert len(packed) == STATE_BITS
        assert decode(packed) == expected
        max_c_words = max(max_c_words, len(state.c_coefficients))
        max_backup_words = max(max_backup_words, len(state.backup_coefficients))

    # Exhaustive four-word values in {0,1,2,3} verify the fixed coefficient
    # widths and that B is needed to continue the BM recurrence.
    seen: dict[tuple[object, ...], tuple[tuple[int, ...], tuple[int, ...]]] = {}
    backup_collision = None
    exhaustive_count = 0
    for prefix in itertools.product(range(4), repeat=4):
        state = bm.bm_prefix_states(prefix, FIELD)[-1]
        exhaustive_count += 1
        max_c_words = max(max_c_words, len(state.c_coefficients))
        max_backup_words = max(max_backup_words, len(state.backup_coefficients))
        key = (state.c_coefficients, state.linear_complexity, state.shift, state.last_discrepancy)
        previous = seen.get(key)
        if previous and previous[0] != state.backup_coefficients:
            if backup_collision is None:
                backup_collision = {
                    "prefix_a": previous[1],
                    "prefix_b": tuple(prefix),
                    "shared_C_L_shift_last": key,
                    "backup_a": previous[0],
                    "backup_b": state.backup_coefficients,
                }
        seen[key] = (state.backup_coefficients, tuple(prefix))

    assert max_c_words == C_WORDS
    assert max_backup_words == B_WORDS
    assert backup_collision is not None
    c4_witness = bm.bm_prefix_states((0, 0, 0, 1), FIELD)[-1]
    assert len(c4_witness.c_coefficients) == C_WORDS and c4_witness.c_coefficients[-1] != 0
    q_floor = INPUT_BITS + STATE_BITS
    receipt = {
        "experiment": "exp-375",
        "status": "NO_GO_COMPLETE_STATE_OUTPUT_FLOOR",
        "scope": "complete standard BM continuation state after four symbols; constant C0=B0=1 omitted",
        "prefix_input": "70 GF(2^12) syndrome words; BM state computed through S0..S3",
        "complete_state_layout": {
            "C1_to_C4": 48,
            "B1": 12,
            "L": L_BITS,
            "shift_minus_one": SHIFT_MINUS_ONE_BITS,
            "last_discrepancy": LAST_DISCREPANCY_BITS,
            "total_output_qubits": STATE_BITS,
        },
        "width_evidence": {
            "max_active_C_words": max_c_words,
            "max_active_backup_words": max_backup_words,
            "C4_witness": [0, 0, 0, 1],
            "bound_reason": "after the fourth symbol L<=4; any backup replacement at index 3 copies an old C with L<=1, so at most B1 is nonconstant",
            "B1_is_required_for_continuation": True,
            "backup_collision": backup_collision,
            "exhaustive_small_alphabet_prefixes": exhaustive_count,
        },
        "classical_checks": {
            "deterministic_prefixes": len(prefixes),
            "packed_state_roundtrip_matches_BM_reference": True,
            "zero_and_degenerate_cases_included": True,
        },
        "resource_floor": {
            "live_input_qubits": INPUT_BITS,
            "complete_state_output_qubits": STATE_BITS,
            "Q_lower_bound": q_floor,
            "Q_cap": Q_CAP,
            "over_cap_before_workspace": q_floor - Q_CAP,
            "paid_toffolis": None,
            "paid_toffolis_reason": "no native circuit synthesized: the persistent interface already exceeds Q cap",
        },
        "native_synthesis": {
            "attempted": False,
            "measured_Q": None,
            "measured_paid_toffolis": None,
            "reason": "the 918-qubit persistent interface floor fails the 900-qubit cap",
        },
        "native_checks": {
            "forward_inverse_cleanup": "NOT_RUN_OUTPUT_FLOOR_EXCEEDS_CAP",
            "syndrome_and_scratch_restoration": "NOT_RUN_NO_NATIVE_CIRCUIT",
            "phase_flips": None,
        },
        "comparison_to_exp373": {
            "exp373_Q": 900,
            "exp373_paid_toffolis": 695,
            "complete_state_output_growth_over_exp373_bits": STATE_BITS - 28,
            "Q_floor_growth_over_exp373": q_floor - 900,
        },
        "decision": "The smallest fixed-width complete BM continuation state requires 78 output bits, so the 840-bit live syndrome bank plus state already needs 918 qubits. This is 18 over the 900 cap before any arithmetic workspace; no native circuit or paid-Toffoli count is claimed.",
    }
    RECEIPT.write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(receipt, indent=2))


if __name__ == "__main__":
    main()
