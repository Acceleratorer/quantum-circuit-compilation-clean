"""All-domain guarded ratio using a branch-swapped denominator sentinel."""
from __future__ import annotations

import hashlib
import json
import random
import sys
from pathlib import Path

import numpy as np


ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parent
KMB = OUT / "guarded_ratio_q78.kmb"
RECEIPT = OUT / "guarded_ratio_q78.json"
sys.path.insert(0, str(ROOT / "src/dqi/pro_q2_897/exp/arithmetic"))
import kickmix as km

sys.modules["circ"] = km
sys.path.insert(0, str(OUT))
sys.path.insert(0, str(ROOT / "experiments/exp-045"))
import division_schedule as ds
from bm_state_model import GF2Field


FIELD = GF2Field(12, 0x1053)
ADDED_QUBITS = 30
BRANCH_STATE_INDEX = 29


def zero_xor(builder, word, target, ladder) -> None:
    assert len(word) == 12 and len(ladder) == 11
    builder.x(word)
    builder.ccx(word[0], word[1], ladder[0])
    for index in range(1, 11):
        builder.ccx(ladder[index - 1], word[index + 1], ladder[index])
    builder.cx(ladder[10], target)
    for index in reversed(range(1, 11)):
        builder.ccx(ladder[index - 1], word[index + 1], ladder[index])
    builder.ccx(word[0], word[1], ladder[0])
    builder.x(word)


def controlled_swap(builder, control, left, right) -> None:
    for a, b in zip(left, right):
        builder.cx(a, b)
        builder.ccx(control, b, a)
        builder.cx(a, b)


def inverse_ratio_map(s0: int, ratio: int, branch: int) -> tuple[int, int]:
    if branch:
        return 0, s0
    return s0, FIELD.mul(s0, ratio)


def main() -> None:
    builder = km.CircuitBuilder()
    words = [builder.alloc_qubits(12) for _ in range(4)]
    added = builder.alloc_qubits(ADDED_QUBITS)
    branch_state = added[BRANCH_STATE_INDEX]
    zero_flag = added[11]
    ladder = added[:11]

    # z=[S0=0]. If z=1, swap S0 and S1: the divider then sees
    # numerator=0 and denominator=old S1, except the valid 0/0 -> 0 case.
    zero_xor(builder, words[0], zero_flag, ladder)
    controlled_swap(builder, zero_flag, words[0], words[1])
    builder.cx(zero_flag, branch_state)
    builder.cx(branch_state, zero_flag)
    peak_division_workspace = ds.divide_in_place(
        builder, words[1], words[0], added[:22]
    )

    circuit = km.Circuit() + builder.finish_circuit()
    circuit.to_file(str(KMB), format="kmb")

    rng = random.Random(3992026)
    rows = [tuple(rng.randrange(4096) for _ in range(4)) for _ in range(64)]
    rows[:8] = [
        (0, 0, 0, 0), (0, 1, 2, 3), (0, 4095, 0, 1), (1, 0, 0, 0),
        (1, 4095, 2, 3), (4095, 1, 4095, 0), (4095, 4095, 17, 23),
        (255, 256, 1023, 2047),
    ]
    initial = np.asarray(rows, dtype=np.uint16)
    expected = initial.copy()
    expected_branch = (initial[:, 0] == 0).astype(np.uint8)
    for index, row in enumerate(initial):
        if row[0] == 0:
            expected[index, 0] = row[1]
            expected[index, 1] = 0
        else:
            expected[index, 1] = FIELD.mul(
                int(row[1]), FIELD.inv(int(row[0]))
            )

    simulator = km.Simulator(batch_size=len(initial), seed=3992026,
                             debug_print=False, counting_operations=True)
    simulator.use_same_registers_as(circuit)
    input_wires = km.array([qubit for word in words for qubit in word])
    simulator.write_across_shots(input_wires, ds.words_to_bits(initial))
    simulator.do(circuit)
    actual = ds.bits_to_words(simulator.read_across_shots(input_wires))
    actual_branch = np.asarray(
        simulator.read_across_shots(km.array([branch_state]))
    ).reshape(-1).astype(np.uint8)
    scratch_wires = km.array([
        added[index] for index in range(ADDED_QUBITS)
        if index != BRANCH_STATE_INDEX
    ])
    scratch_clean = not np.any(simulator.read_across_shots(scratch_wires))
    phase_flips = int(np.count_nonzero(simulator.read_phase_flipped_across_shots()))
    roundtrip = [
        inverse_ratio_map(int(out[0]), int(out[1]), int(flag))
        == (int(source[0]), int(source[1]))
        for source, out, flag in zip(initial, actual, actual_branch)
    ]
    assert np.array_equal(actual, expected)
    assert np.array_equal(actual_branch, expected_branch)
    assert all(roundtrip)
    assert scratch_clean and phase_flips == 0

    with KMB.open("rb") as source:
        digest = hashlib.file_digest(source, "sha256").hexdigest()
    receipt = {
        "experiment": "exp-393-guarded-ratio-q78",
        "status": "PASS_ALL_DOMAIN_GUARDED_RATIO_Q78",
        "scope": "A reversible guarded first-ratio primitive for every GF(2^12) pair (S0,S1), with two remaining prefix words carried through. It is not the complete four-symbol BM-state map.",
        "map": {
            "S0_nonzero": "S0 <- S0; S1 <- S1/S0; branch_state <- 0",
            "S0_zero": "swap S0,S1; then divide 0 by old S1 (0 when old S1=0); branch_state <- 1",
            "inverse": "if branch_state=1, (old S0,old S1)=(0,new S0); otherwise (old S0,old S1)=(new S0,new S0*new S1)",
        },
        "resources": {
            "prefix_bits": 48,
            "added_qubits": ADDED_QUBITS,
            "peak_qubits": int(circuit.num_qubits),
            "division_peak_borrowed_workspace": peak_division_workspace,
            "exceptional_payload_qubits": 0,
            "branch_state_qubits": 1,
            "static_paid_toffolis": int(circuit.operation_statistics().num_toffoli_like),
            "dynamic_paid_toffolis_over_samples": int(simulator.operation_statistics().num_toffoli_like),
            "kmb": KMB.name,
            "sha256": digest,
        },
        "verification": {
            "field": "GF(2^12), modulus 0x1053",
            "samples": len(initial),
            "zero_denominator_cases": int(np.count_nonzero(initial[:, 0] == 0)),
            "nonzero_denominator_cases": int(np.count_nonzero(initial[:, 0] != 0)),
            "full_pair_map_matches_classical": True,
            "sampled_inverse_roundtrip": all(roundtrip),
            "all_nonstate_added_wires_clean": scratch_clean,
            "phase_flips": phase_flips,
        },
        "limitation": "This removes the 12-bit exceptional-payload obstruction for the first ratio by borrowing the denominator register on S0=0. It still does not form C1..C4, B1, last discrepancy, L, or shift for the complete four-symbol BM state.",
    }
    RECEIPT.write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(receipt, indent=2))


if __name__ == "__main__":
    main()
