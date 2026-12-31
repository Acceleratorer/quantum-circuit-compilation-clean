"""Rewrite the p=0,q=0,w!=0 pivot-code branch into packed BM state."""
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
KMB = OUT / "pivot_state_p0_q0wnz_exp400.kmb"
RECEIPT = OUT / "pivot_state_p0_q0wnz_exp400.json"
sys.path.insert(0, str(ROOT / "src/dqi/pro_q2_897/exp/arithmetic"))
import kickmix as km

sys.modules["circ"] = km
import field as ar
import lowwidth as lw
sys.path.insert(0, str(OUT))
sys.path.insert(0, str(ROOT / "experiments/exp-045"))
import division_schedule as ds
import pivot_ratio_code_q78 as pivot
import pivot_to_bm_state as formulas
from bm_state_model import GF2Field


FIELD = GF2Field(12, 0x1053)
ADDED_QUBITS = 30
PIVOT_FLAG_INDICES = (27, 28, 29)


def and5_xor(builder, pivot_flags, q_zero, w_zero, target, scratch):
    assert len(pivot_flags) == 3 and len(scratch) >= 3
    for flag in pivot_flags:
        builder.x(flag)
    builder.ccx(pivot_flags[0], pivot_flags[1], scratch[0])
    builder.ccx(scratch[0], pivot_flags[2], scratch[1])
    builder.ccx(scratch[1], q_zero, scratch[2])
    builder.ccx(scratch[2], w_zero, target)
    builder.ccx(scratch[1], q_zero, scratch[2])
    builder.ccx(scratch[0], pivot_flags[2], scratch[1])
    builder.ccx(pivot_flags[0], pivot_flags[1], scratch[0])
    for flag in pivot_flags:
        builder.x(flag)


def controlled_swap(builder, control, left, right):
    for a, b in zip(left, right):
        builder.cx(a, b)
        builder.ccx(control, b, a)
        builder.cx(a, b)


def and5_xor_w_nonzero(builder, pivot_flags, q_zero, w_zero, target, scratch):
    builder.x(w_zero)
    and5_xor(builder, pivot_flags, q_zero, w_zero, target, scratch)
    builder.x(w_zero)


def controlled_mul_xor(builder, x, y, target, control, product_scratch):
    """Add x*y to target only when control=1, using exact Toffolis."""
    assert len(x) == len(y) == len(target)
    n = len(x)
    for mask, output_vector in ar.tensor(n):
        indices = list(ar.bits(mask))
        pivot = indices[0]
        left, right = x[pivot], y[pivot]
        for index in indices[1:]:
            builder.cx(x[index], left)
            builder.cx(y[index], right)
        builder.ccx(left, right, product_scratch)
        for index in ar.bits(output_vector):
            builder.ccx(product_scratch, control, target[index])
        builder.ccx(left, right, product_scratch)
        for index in reversed(indices[1:]):
            builder.cx(y[index], right)
            builder.cx(x[index], left)


def field_values(bit_rows):
    rows = np.asarray(bit_rows, dtype=np.uint16).reshape(-1, 12)
    return (rows * (np.uint16(1) << np.arange(12, dtype=np.uint16))).sum(axis=1)


def read_state_key(words, backup, last, metadata):
    keys = []
    for c_words, b_value, d_value, meta in zip(words, backup, last, metadata):
        coefficients = [int(value) for value in c_words]
        while coefficients and coefficients[-1] == 0:
            coefficients.pop()
        b_value = int(b_value)
        linear = int(sum(int(meta[i]) << i for i in range(3)))
        shift = int(sum(int(meta[i + 3]) << i for i in range(3)))
        keys.append((tuple(coefficients), (b_value,) if b_value else (), linear, shift, int(d_value)))
    return keys


def main() -> None:
    builder = km.CircuitBuilder()
    words = [builder.alloc_qubits(12) for _ in range(4)]
    added = builder.alloc_qubits(ADDED_QUBITS)
    workspace = added[:22]
    pivot_flags = km.array([added[index] for index in PIVOT_FLAG_INDICES])

    peak_division_workspace = 0
    for numerator_index, flag_index in zip((1, 2, 3), PIVOT_FLAG_INDICES):
        peak_division_workspace = max(
            peak_division_workspace,
            pivot.guarded_ratio(
                builder, words[numerator_index], words[0], added[flag_index], workspace
            ),
        )

    temporary_square = added[:12]
    square = ar.square_columns(12)
    ar.linear_xor(builder, words[1], temporary_square, square)
    ar.linear_xor(builder, words[1], words[2], square)
    scratch_borrow = ds.BorrowedScratchBuilder(builder, [added[24]])
    ar.mul_xor(scratch_borrow, words[1], temporary_square, words[3])
    scratch_borrow.assert_released()
    ar.linear_xor(builder, words[1], temporary_square, square)

    q_zero, w_zero, branch = added[24], added[25], added[26]
    pivot.zero_xor(builder, words[2], q_zero, temporary_square[:11])
    pivot.zero_xor(builder, words[3], w_zero, temporary_square[:11])
    and5_xor_w_nonzero(builder, pivot_flags, q_zero, w_zero, branch, temporary_square[:3])

    # Clear the zero-test flags while keeping the branch predicate live.
    pivot.zero_xor(builder, words[2], q_zero, temporary_square[:11])
    pivot.zero_xor(builder, words[3], w_zero, temporary_square[:11])
    # Keep the predicate on one wire; the two cleared zero-test wires become
    # temporary inverse workspace and then final L bits.
    branch_control, product_scratch = branch, added[25]
    last_word = added[12:24]

    # Stream inv(w) in place using caller-owned clean scratch. Use q as an
    # off-branch-safe target for a*w, then reverse the in-place inverse before
    # packing C3 and last.
    controlled_mul_xor(builder, words[0], words[3], words[2],
                       branch_control, product_scratch)
    forward_workspace = ds.BorrowedScratchBuilder(
        builder, list(added[:12]) + [added[24]]
    )
    transcript = lw.inverse_stream_forward(forward_workspace, words[3])
    forward_workspace.assert_released()
    controlled_swap(builder, branch_control, words[0], words[1])
    controlled_mul_xor(builder, words[2], words[3], words[1],
                       branch_control, product_scratch)
    reverse_workspace = ds.BorrowedScratchBuilder(
        builder, list(added[:26])
    )
    ar.inverse_inplace_reverse(reverse_workspace, words[3], transcript)
    reverse_workspace.assert_released()

    # B1=R1, C3=w, and shift=1. L0/L1 already hold the branch predicate.
    for index in range(12):
        builder.ccx(branch_control, words[0][index], added[index])
        builder.ccx(branch_control, words[2][index], last_word[index])
    controlled_swap(builder, branch_control, words[2], words[3])
    for index in range(12):
        builder.ccx(branch_control, last_word[index], words[3][index])
    builder.cx(branch_control, added[24])
    builder.cx(branch_control, added[25])
    builder.cx(branch_control, added[27])
    builder.cx(added[24], branch_control)

    circuit = km.Circuit() + builder.finish_circuit()
    circuit.to_file(str(KMB), format="kmb")

    small = GF2Field(2, 0b111)
    embedding_root = next(
        value for value in range(FIELD.order)
        if FIELD.mul(value, value) ^ value ^ 1 == 0
    )
    embedding = (0, 1, embedding_root, embedding_root ^ 1)
    gf4_prefixes = list(itertools.product(range(4), repeat=4))
    embedded = [tuple(embedding[value] for value in row) for row in gf4_prefixes]
    rng = random.Random(4022026)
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
    encoded, encoded_flags = pivot.encode_values(values, FIELD)
    expected_words = encoded.copy()
    expected_last = np.zeros(len(values), dtype=np.uint16)
    expected_backup = np.zeros(len(values), dtype=np.uint16)
    expected_metadata = np.zeros((len(values), 6), dtype=np.uint8)
    target_count = 0

    for index, (code, flags) in enumerate(zip(encoded, encoded_flags)):
        a, r, t, u = (int(value) for value in code)
        q = t ^ FIELD.mul(r, r)
        w = u ^ FIELD.mul(FIELD.mul(r, r), r)
        selected = tuple(int(value) for value in flags) == (0, 0, 0) and q == 0 and w != 0
        expected_words[index, 2] = q
        expected_words[index, 3] = w
        if selected:
            target_count += 1
            expected_words[index] = (r, 0, w, 0)
            expected_backup[index] = r
            expected_last[index] = FIELD.mul(a, w)
            expected_metadata[index, 0:2] = 1
            expected_metadata[index, 3] = 1
            expected_key = formulas.packed_state_from_pivot(code, flags, FIELD)
            modeled_key = formulas.bm.bm_prefix_states(prefixes[index], FIELD)[-1].key()
            if expected_key != modeled_key:
                raise AssertionError((prefixes[index], expected_key, modeled_key))
        else:
            expected_metadata[index, 3:] = flags

    simulator = km.Simulator(batch_size=len(values), seed=4022026,
                             debug_print=False, counting_operations=True)
    simulator.use_same_registers_as(circuit)
    input_wires = km.array([qubit for word in words for qubit in word])
    simulator.write_across_shots(input_wires, ds.words_to_bits(values))
    simulator.do(circuit)
    actual_words = ds.bits_to_words(simulator.read_across_shots(input_wires))
    actual_extra = np.asarray(simulator.read_across_shots(added), dtype=np.uint8).T
    actual_backup = field_values(actual_extra[:, :12])
    actual_last = field_values(actual_extra[:, 12:24])
    actual_metadata = actual_extra[:, 24:30]
    actual_keys = read_state_key(actual_words, actual_backup, actual_last, actual_metadata)

    expected_keys = []
    for index, prefix in enumerate(prefixes):
        if expected_last[index] or expected_backup[index]:
            expected_keys.append(formulas.bm.bm_prefix_states(prefix, FIELD)[-1].key())
        else:
            coefficients = tuple(int(value) for value in expected_words[index])
            while coefficients and coefficients[-1] == 0:
                coefficients = coefficients[:-1]
            linear = sum(int(expected_metadata[index, i]) << i for i in range(3))
            shift = sum(int(expected_metadata[index, i + 3]) << i for i in range(3))
            expected_keys.append((coefficients, (), linear, shift, 0))

    scratch_clean = not np.any(actual_extra[:, 26])
    phase_flips = int(np.count_nonzero(simulator.read_phase_flipped_across_shots()))
    assert np.array_equal(actual_words, expected_words)
    assert np.array_equal(actual_backup, expected_backup)
    assert np.array_equal(actual_last, expected_last)
    assert np.array_equal(actual_metadata, expected_metadata)
    assert scratch_clean and phase_flips == 0, {
        "scratch_clean": scratch_clean,
        "phase_flips": phase_flips,
        "extra_counts": [int(np.count_nonzero(actual_extra[:, bit])) for bit in range(30)],
    }
    selected_matches = sum(actual_keys[i] == expected_keys[i] for i in range(len(prefixes))
                           if expected_last[i] or expected_backup[i])
    assert selected_matches == target_count

    with KMB.open("rb") as source:
        digest = hashlib.file_digest(source, "sha256").hexdigest()
    receipt = {
        "experiment": "exp-400-pivot-state-p0-q0-w-nonzero-streamed-inverse",
        "status": "PASS_P0_Q0_W_NONZERO_BRANCH_REWRITE_Q78_STREAMED_INVERSE",
        "scope": "Q78 rewrite of p=0,q=0,w!=0 from the complete pivot-ratio code into packed BM state, using a streamed in-place inverse and caller-borrowed scratch.",
        "branch": {
            "predicate": "p=0, q=R2+R1^2=0, w=R3+R1^3!=0",
            "packed_state": "C1=R1; C3=w; B1=R1; L=3; shift=1; last=a*w",
            "preservation": "The branch predicate is retained through streamed inverse(w); q temporarily holds a*w, then a is cleared with (a*w)/w before inverse(w) is reversed and C3/last are packed.",
        },
        "resources": {
            "peak_qubits": int(circuit.num_qubits),
            "fits_78_qubit_floor": int(circuit.num_qubits) <= 78,
            "prefix_bits": 48,
            "added_qubits": ADDED_QUBITS,
            "peak_division_workspace": peak_division_workspace,
            "streamed_inverse_forward_borrowed_qubits": forward_workspace.peak_in_use,
            "streamed_inverse_reverse_borrowed_qubits": reverse_workspace.peak_in_use,
            "static_paid_toffolis": int(circuit.operation_statistics().num_toffoli_like),
            "dynamic_paid_toffolis_over_samples": int(simulator.operation_statistics().num_toffoli_like),
            "kmb": KMB.name,
            "sha256": digest,
        },
        "verification": {
            "GF4_exhaustive_embedded_prefixes": len(embedded),
            "GF2_12_prefixes": len(gf12_prefixes),
            "selected_p0_q0_w_nonzero_cases": target_count,
            "selected_cases_match_classical_BM_model": selected_matches == target_count,
            "hybrid_output_matches_formula": True,
            "B1_last_L_shift_and_pivot_bits_match": True,
            "temporary_flags_clean": scratch_clean,
            "phase_flips": phase_flips,
        },
        "limitation": "Only the p=0,q=0,w!=0 BM branch is rewritten by this artifact. Other BM branches remain unconverted.",
    }
    RECEIPT.write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(receipt, indent=2))


if __name__ == "__main__":
    main()
