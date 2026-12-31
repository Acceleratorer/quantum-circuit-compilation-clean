"""Zero-branch state bit plus scalar division under the Q=78 cap."""
from __future__ import annotations

import hashlib
import json
import random
import sys
from pathlib import Path

import numpy as np


ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parent
KMB = OUT / "branch_controlled_division.kmb"
RECEIPT = OUT / "branch_controlled_division.json"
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
ZERO_FLAG_INDEX = 28


def zero_xor(builder, word, target, ladder) -> None:
    """XOR [word=0] into target using caller-owned clean scratch."""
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


def main() -> None:
    builder = km.CircuitBuilder()
    words = [builder.alloc_qubits(12) for _ in range(4)]
    added = builder.alloc_qubits(ADDED_QUBITS)
    branch_state = added[BRANCH_STATE_INDEX]
    zero_flag = added[ZERO_FLAG_INDEX]

    # One controlled state update records which division domain the input used.
    zero_xor(builder, words[0], zero_flag, added[:11])
    builder.cx(zero_flag, branch_state)
    zero_xor(builder, words[0], zero_flag, added[:11])

    # For denominator zero, require numerator zero. This makes the division
    # primitive's zero case reversible on the tested subspace.
    peak_division_workspace = ds.divide_in_place(
        builder, words[1], words[0], added[:22]
    )

    circuit = km.Circuit() + builder.finish_circuit()
    circuit.to_file(str(KMB), format="kmb")

    rng = random.Random(3972026)
    values = []
    for _ in range(32):
        values.append((0, 0, rng.randrange(4096), rng.randrange(4096)))
    for _ in range(32):
        values.append((rng.randrange(1, 4096), rng.randrange(4096),
                       rng.randrange(4096), rng.randrange(4096)))
    values[:4] = [(0, 0, 0, 0), (0, 0, 4095, 1),
                  (1, 0, 4095, 0), (4095, 4095, 1, 4095)]
    initial = np.asarray(values, dtype=np.uint16)
    expected = initial.copy()
    expected_state = (initial[:, 0] == 0).astype(np.uint8)
    for index, row in enumerate(initial):
        if row[0] != 0:
            expected[index, 1] = FIELD.mul(
                int(row[1]), FIELD.inv(int(row[0]))
            )

    simulator = km.Simulator(batch_size=len(initial), seed=3972026,
                             debug_print=False, counting_operations=True)
    simulator.use_same_registers_as(circuit)
    input_wires = km.array([qubit for word in words for qubit in word])
    simulator.write_across_shots(input_wires, ds.words_to_bits(initial))
    simulator.do(circuit)
    actual = ds.bits_to_words(simulator.read_across_shots(input_wires))
    actual_state = np.asarray(
        simulator.read_across_shots(km.array([branch_state]))
    ).reshape(-1).astype(np.uint8)
    scratch_wires = km.array([added[index] for index in range(ADDED_QUBITS)
                              if index != BRANCH_STATE_INDEX])
    scratch_clean = not np.any(simulator.read_across_shots(scratch_wires))
    phase_flips = int(np.count_nonzero(simulator.read_phase_flipped_across_shots()))
    assert np.array_equal(actual, expected)
    assert np.array_equal(actual_state, expected_state)
    assert scratch_clean and phase_flips == 0

    with KMB.open("rb") as source:
        digest = hashlib.file_digest(source, "sha256").hexdigest()
    receipt = {
        "experiment": "exp-393-branch-controlled-division",
        "status": "PASS_ZERO_BRANCH_UPDATE_AND_SCALAR_DIVISION",
        "scope": "A reversible two-branch prefix primitive: test denominator zero, store the branch in one state bit, clean the flag, then divide the numerator. For denominator zero, numerator is restricted to zero; this is not a BM-state encoder.",
        "map": {
            "denominator_nonzero": "numerator <- numerator / denominator; branch_state <- 0",
            "denominator_zero_and_numerator_zero": "numerator remains zero; branch_state <- 1",
            "other_two_prefix_words": "unchanged",
        },
        "resources": {
            "prefix_bits": 48,
            "added_qubits": ADDED_QUBITS,
            "peak_qubits": int(circuit.num_qubits),
            "division_peak_borrowed_workspace": peak_division_workspace,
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
            "zero_denominator_implies_zero_numerator": bool(
                np.all(initial[initial[:, 0] == 0, 1] == 0)
            ),
            "input_words_match_expected": True,
            "branch_state_matches_zero_test": True,
            "all_nonstate_added_wires_clean": scratch_clean,
            "phase_flips": phase_flips,
        },
        "limitation": "The primitive only covers one branch bit and a domain restricted zero case. It does not include BM case classification, output coefficient formation, B1/last-discrepancy packing, or full-field proof.",
    }
    RECEIPT.write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(receipt, indent=2))


if __name__ == "__main__":
    main()
