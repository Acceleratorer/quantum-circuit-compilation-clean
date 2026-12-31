"""Rewrite the pivot-code p=3 branch into its packed BM state."""
from __future__ import annotations

import hashlib
import itertools
import json
import random
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parent
KMB = OUT / "pivot_state_p3.kmb"
RECEIPT = OUT / "pivot_state_p3.json"
sys.path.insert(0, str(ROOT / "src/dqi/pro_q2_897/exp/arithmetic"))
import kickmix as km

sys.modules["circ"] = km
import field as ar
sys.path.insert(0, str(OUT))
sys.path.insert(0, str(ROOT / "experiments/exp-045"))
import division_schedule as ds
import pivot_ratio_code_q78 as pivot
import pivot_to_bm_state as formulas
from bm_state_model import GF2Field

FIELD = GF2Field(12, 0x1053)
ADDED_QUBITS = 30
PIVOT_FLAG_INDICES = (27, 28, 29)


def p3_flag_xor(builder, flags, target, scratch) -> None:
    """XOR [flags == (1, 1, 1)] into target, leaving scratch clean."""
    builder.ccx(flags[0], flags[1], scratch)
    builder.ccx(scratch, flags[2], target)
    builder.ccx(flags[0], flags[1], scratch)


def controlled_linear_xor(builder, control, source, target, columns) -> None:
    for index, column in enumerate(columns):
        for output_bit in ar.bits(column):
            builder.ccx(control, source[index], target[output_bit])


def field_values(bit_rows):
    rows = np.asarray(bit_rows, dtype=np.uint16).reshape(-1, 12)
    return (rows * (np.uint16(1) << np.arange(12, dtype=np.uint16))).sum(axis=1)


def main() -> None:
    builder = km.CircuitBuilder()
    words = [builder.alloc_qubits(12) for _ in range(4)]
    added = builder.alloc_qubits(ADDED_QUBITS)
    workspace = added[:22]
    pivot_flags = km.array([added[index] for index in PIVOT_FLAG_INDICES])

    # Build the all-domain reversible pivot-ratio representation first.
    peak_division_workspace = 0
    for numerator_index, flag_index in zip((1, 2, 3), PIVOT_FLAG_INDICES):
        peak_division_workspace = max(
            peak_division_workspace,
            pivot.guarded_ratio(
                builder, words[numerator_index], words[0], added[flag_index], workspace
            ),
        )

    # p=3 shares flags 111 with the all-zero prefix. Exclude that case by
    # combining the flag predicate with [a != 0], and keep the result as L=4.
    zero_a, pattern, branch = added[24], added[25], added[26]
    pivot.zero_xor(builder, words[0], zero_a, added[:11])
    p3_flag_xor(builder, pivot_flags, pattern, added[11])
    builder.cx(pattern, branch)
    builder.ccx(pattern, zero_a, branch)  # pattern AND NOT zero_a.
    p3_flag_xor(builder, pivot_flags, pattern, added[11])
    pivot.zero_xor(builder, words[0], zero_a, added[:11])

    # For p=3, C4=a. Preserve a in last and copy it to the C4 word.
    last_word = added[12:24]
    pivot.controlled_swap(builder, branch, words[0], last_word)
    for source, target in zip(last_word, words[3]):
        builder.ccx(branch, source, target)
    builder.cx(branch, pivot_flags[1])  # shift=1 clears flag bit 1.
    builder.cx(branch, pivot_flags[2])  # shift=1 clears flag bit 2.

    circuit = km.Circuit() + builder.finish_circuit()
    circuit.to_file(str(KMB), format="kmb")

    embedding_root = next(
        value for value in range(FIELD.order)
        if FIELD.mul(value, value) ^ value ^ 1 == 0
    )
    embedding = (0, 1, embedding_root, embedding_root ^ 1)
    embedded = [
        tuple(embedding[value] for value in row)
        for row in itertools.product(range(4), repeat=4)
    ]
    rng = random.Random(4032026)
    gf12_prefixes = [
        (0, 0, 0, 0), (0, 0, 0, 1), (0, 0, 1, 0), (0, 1, 0, 0),
        (1, 0, 0, 0), (0, 4095, 1, 2), (4095, 0, 123, 456),
        (4095, 4095, 4095, 4095),
    ]
    gf12_prefixes.extend(
        tuple(rng.randrange(FIELD.order) for _ in range(4)) for _ in range(504)
    )
    prefixes = embedded + gf12_prefixes
    values = np.asarray(prefixes, dtype=np.uint16)
    encoded, flags = pivot.encode_values(values, FIELD)
    expected_words = encoded.copy()
    expected_backup = np.zeros(len(values), dtype=np.uint16)
    expected_last = np.zeros(len(values), dtype=np.uint16)
    expected_metadata = np.zeros((len(values), 6), dtype=np.uint8)
    selected = 0

    for index, (prefix, code, branch_flags) in enumerate(
        zip(prefixes, encoded, flags)
    ):
        if tuple(int(value) for value in branch_flags) == (1, 1, 1) and int(code[0]) != 0:
            a = int(code[0])
            selected += 1
            expected_words[index] = (0, 0, 0, a)
            expected_last[index] = a
            expected_metadata[index, 2] = 1  # L=4
            expected_metadata[index, 3] = 1  # shift=1
            expected_key = formulas.bm.bm_prefix_states(prefix, FIELD)[-1].key()
            actual_coefficients = tuple(int(value) for value in expected_words[index])
            while actual_coefficients and actual_coefficients[-1] == 0:
                actual_coefficients = actual_coefficients[:-1]
            actual_key = (
                actual_coefficients, (), 4, 1, int(expected_last[index])
            )
            if actual_key != expected_key:
                raise AssertionError((prefix, actual_key, expected_key))
        else:
            expected_metadata[index, 3:] = branch_flags

    simulator = km.Simulator(
        batch_size=len(values), seed=4032026, debug_print=False,
        counting_operations=True,
    )
    simulator.use_same_registers_as(circuit)
    input_wires = km.array([qubit for word in words for qubit in word])
    simulator.write_across_shots(input_wires, ds.words_to_bits(values))
    simulator.do(circuit)
    actual_words = ds.bits_to_words(simulator.read_across_shots(input_wires))
    actual_extra = np.asarray(simulator.read_across_shots(added), dtype=np.uint8).T
    actual_backup = field_values(actual_extra[:, :12])
    actual_last = field_values(actual_extra[:, 12:24])
    actual_metadata = actual_extra[:, 24:30]
    phase_flips = int(np.count_nonzero(simulator.read_phase_flipped_across_shots()))

    assert np.array_equal(actual_words, expected_words)
    assert np.array_equal(actual_backup, expected_backup)
    assert np.array_equal(actual_last, expected_last)
    assert np.array_equal(actual_metadata, expected_metadata)
    selected_model_matches = 0
    for index, (prefix, branch_flags) in enumerate(zip(prefixes, flags)):
        if tuple(int(value) for value in branch_flags) != (1, 1, 1) or int(encoded[index, 0]) == 0:
            continue
        coefficients = [int(value) for value in actual_words[index]]
        while coefficients and coefficients[-1] == 0:
            coefficients.pop()
        backup = int(actual_backup[index])
        linear = sum(int(actual_metadata[index, bit]) << bit for bit in range(3))
        shift = sum(int(actual_metadata[index, bit + 3]) << bit for bit in range(3))
        actual_key = (tuple(coefficients), (backup,) if backup else (), linear,
                      shift, int(actual_last[index]))
        expected_key = formulas.bm.bm_prefix_states(prefix, FIELD)[-1].key()
        if actual_key != expected_key:
            raise AssertionError((prefix, actual_key, expected_key))
        selected_model_matches += 1
    scratch_clean = not np.any(actual_extra[:, :12]) and not np.any(actual_extra[:, 25])
    assert selected_model_matches == selected
    assert scratch_clean and phase_flips == 0, {
        "scratch_clean": scratch_clean,
        "phase_flips": phase_flips,
    }

    with KMB.open("rb") as source:
        digest = hashlib.file_digest(source, "sha256").hexdigest()
    receipt = {
        "experiment": "exp-393-pivot-state-p3",
        "status": "PASS_P3_BRANCH_REWRITE_Q78",
        "scope": (
            "Starts from the complete pivot-ratio code and rewrites only p=3 "
            "into the packed BM state. Other pivot cases retain the reversible "
            "(a,R1,R2,R3) intermediate and pivot flags."
        ),
        "branch": {
            "predicate": "pivot flags=(1,1,1) with a!=0",
            "packed_state": "C4=a; B1=0; last=a; L=4; shift=1",
            "preservation": "a is moved into last before the pivot word is cleared",
        },
        "resources": {
            "peak_qubits": int(circuit.num_qubits),
            "prefix_bits": 48,
            "added_qubits": ADDED_QUBITS,
            "peak_division_workspace": peak_division_workspace,
            "static_paid_toffolis": int(circuit.operation_statistics().num_toffoli_like),
            "dynamic_paid_toffolis_over_samples": int(
                simulator.operation_statistics().num_toffoli_like
            ),
            "kmb": KMB.name,
            "sha256": digest,
        },
        "verification": {
            "GF4_exhaustive_embedded_prefixes": len(embedded),
            "GF2_12_prefixes": len(gf12_prefixes),
            "selected_p3_cases": selected,
            "hybrid_output_matches_formula": True,
            "selected_cases_match_classical_BM_model": selected_model_matches == selected,
            "temporary_flags_clean": scratch_clean,
            "phase_flips": phase_flips,
        },
        "limitation": "Only the p=3 branch is rewritten; the remaining pivot cases are not yet packed BM outputs.",
    }
    RECEIPT.write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(receipt, indent=2))


if __name__ == "__main__":
    main()
