"""All-domain four-symbol pivot-ratio code using only 30 added qubits."""
from __future__ import annotations

import hashlib
import json
import random
import sys
from pathlib import Path

import numpy as np


ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parent
KMB = OUT / "pivot_ratio_code_q78.kmb"
RECEIPT = OUT / "pivot_ratio_code_q78.json"
sys.path.insert(0, str(ROOT / "src/dqi/pro_q2_897/exp/arithmetic"))
import kickmix as km

sys.modules["circ"] = km
sys.path.insert(0, str(OUT))
sys.path.insert(0, str(ROOT / "experiments/exp-045"))
import division_schedule as ds
from bm_state_model import GF2Field


FIELD = GF2Field(12, 0x1053)
ADDED_QUBITS = 30
WORKSPACE_QUBITS = 22
FLAG_INDICES = (27, 28, 29)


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


def guarded_ratio(builder, numerator, denominator, output_flag, workspace) -> int:
    """Guard division at y=0 by pivot-swapping y/x and recording the branch."""
    zero_flag = workspace[11]
    zero_xor(builder, denominator, zero_flag, workspace[:11])
    controlled_swap(builder, zero_flag, denominator, numerator)
    builder.cx(zero_flag, output_flag)
    builder.cx(output_flag, zero_flag)
    return ds.divide_in_place(builder, numerator, denominator, workspace)


def encode_values(values: np.ndarray, field: GF2Field):
    encoded = values.copy()
    flags = np.zeros((len(values), 3), dtype=np.uint8)
    for row_index, row in enumerate(values):
        pivot = None
        for bit, value in enumerate(row):
            if value:
                pivot = bit
                break
        if pivot is None:
            flags[row_index] = 1
            encoded[row_index] = 0
            continue

        flags[row_index, :pivot] = 1
        pivot_value = int(row[pivot])
        encoded[row_index, 0] = pivot_value
        encoded[row_index, 1:] = 0
        for index in range(pivot + 1, 4):
            encoded[row_index, index] = field.mul(int(row[index]), field.inv(pivot_value))
    return encoded, flags


def decode_values(encoded: np.ndarray, flags: np.ndarray, field: GF2Field):
    restored = np.zeros_like(encoded)
    for row_index, (row, branch) in enumerate(zip(encoded, flags)):
        pivot_value = int(row[0])
        if tuple(int(x) for x in branch) == (0, 0, 0):
            pivot = 0
        elif tuple(int(x) for x in branch) == (1, 0, 0):
            pivot = 1
        elif tuple(int(x) for x in branch) == (1, 1, 0):
            pivot = 2
        elif tuple(int(x) for x in branch) == (1, 1, 1):
            pivot = 3 if pivot_value else 4
        else:
            raise AssertionError(f"invalid pivot flags {branch}")
        if pivot < 4:
            restored[row_index, pivot] = pivot_value
            for index in range(pivot + 1, 4):
                restored[row_index, index] = field.mul(
                    pivot_value, int(row[index])
                )
    return restored


def main() -> None:
    builder = km.CircuitBuilder()
    words = [builder.alloc_qubits(12) for _ in range(4)]
    added = builder.alloc_qubits(ADDED_QUBITS)
    workspace = added[:WORKSPACE_QUBITS]
    flags = km.array([added[index] for index in FLAG_INDICES])
    peak_workspace = 0
    for numerator_index, flag_index in zip((1, 2, 3), FLAG_INDICES):
        peak_workspace = max(
            peak_workspace,
            guarded_ratio(
                builder,
                words[numerator_index],
                words[0],
                added[flag_index],
                workspace,
            ),
        )

    circuit = km.Circuit() + builder.finish_circuit()
    circuit.to_file(str(KMB), format="kmb")

    rng = random.Random(4002026)
    rows = [tuple(rng.randrange(4096) for _ in range(4)) for _ in range(64)]
    rows[:8] = [
        (0, 0, 0, 0), (0, 0, 0, 1), (0, 0, 1, 0), (0, 1, 0, 0),
        (1, 0, 0, 0), (0, 0, 4095, 4095), (0, 4095, 1, 0),
        (4095, 4095, 17, 23),
    ]
    values = np.asarray(rows, dtype=np.uint16)
    expected, expected_flags = encode_values(values, FIELD)

    simulator = km.Simulator(batch_size=len(values), seed=4002026,
                             debug_print=False, counting_operations=True)
    simulator.use_same_registers_as(circuit)
    input_wires = km.array([qubit for word in words for qubit in word])
    simulator.write_across_shots(input_wires, ds.words_to_bits(values))
    simulator.do(circuit)
    actual = ds.bits_to_words(simulator.read_across_shots(input_wires))
    actual_flag_bits = np.asarray(simulator.read_across_shots(flags), dtype=np.uint8).T
    actual_flags = actual_flag_bits
    scratch_wires = km.array([
        added[index] for index in range(ADDED_QUBITS)
        if index not in FLAG_INDICES
    ])
    scratch_clean = not np.any(simulator.read_across_shots(scratch_wires))
    phase_flips = int(np.count_nonzero(simulator.read_phase_flipped_across_shots()))
    restored = decode_values(actual, actual_flags, FIELD)
    assert np.array_equal(actual, expected)
    assert np.array_equal(actual_flags, expected_flags)
    assert np.array_equal(restored, values)
    assert scratch_clean and phase_flips == 0

    with KMB.open("rb") as source:
        digest = hashlib.file_digest(source, "sha256").hexdigest()
    receipt = {
        "experiment": "exp-393-pivot-ratio-code-q78",
        "status": "PASS_ALL_DOMAIN_FOUR_SYMBOL_PIVOT_RATIO_CODE_Q78",
        "scope": "Reversible all-domain code for four GF(2^12) symbols: first nonzero pivot plus ratios of trailing symbols and three pivot-location bits. This is not the BM-state output.",
        "code": {
            "pivot": "first nonzero S_i, or zero for the all-zero prefix",
            "field_words": "pivot value followed by S_j/pivot for j after the first nonzero; earlier and unused words are zero",
            "flags": "(S0=0, pivot after S1=0, pivot after S2=0); all-zero is distinguished by zero pivot with flags 111",
            "inverse": "reconstruct the pivot and multiply each encoded trailing ratio by the pivot",
        },
        "resources": {
            "prefix_bits": 48,
            "added_qubits": ADDED_QUBITS,
            "peak_qubits": int(circuit.num_qubits),
            "peak_division_workspace": peak_workspace,
            "persistent_flag_bits": len(FLAG_INDICES),
            "static_paid_toffolis": int(circuit.operation_statistics().num_toffoli_like),
            "dynamic_paid_toffolis_over_samples": int(simulator.operation_statistics().num_toffoli_like),
            "kmb": KMB.name,
            "sha256": digest,
        },
        "verification": {
            "field": "GF(2^12), modulus 0x1053",
            "samples": len(values),
            "all_zero_case_included": True,
            "first_nonzero_positions_in_samples": [
                int(next((index for index, value in enumerate(row) if value), 4))
                for row in values
            ],
            "encoded_words_match_classical_code": True,
            "flags_match_classical_code": True,
            "sampled_decode_roundtrip": True,
            "all_nonstate_added_wires_clean": scratch_clean,
            "phase_flips": phase_flips,
        },
        "limitation": "This is an injective reversible pivot-ratio representation, not the packed BM state. It demonstrates that all three denominator-zero branches can be handled with 22 workspace wires reused serially, but coefficient formation and BM state packing are still required.",
    }
    RECEIPT.write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(receipt, indent=2))


if __name__ == "__main__":
    main()
