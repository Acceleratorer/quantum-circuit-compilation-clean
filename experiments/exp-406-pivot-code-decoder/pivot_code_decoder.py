"""Decode the all-domain pivot-ratio code to the prefix in-place at Q=78."""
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
KMB = OUT / "pivot_code_decoder.kmb"
RECEIPT = OUT / "result.json"
sys.path.insert(0, str(ROOT / "src/dqi/pro_q2_897/exp/arithmetic"))
import kickmix as km

sys.modules["circ"] = km
import field as ar
import lowwidth as lw
sys.path.insert(0, str(ROOT / "experiments/exp-393-dqi-state-oracle"))
import division_schedule as ds
import pivot_ratio_code_q78 as pivot
import pivot_to_bm_state as formulas
from bm_state_model import GF2Field


FIELD = GF2Field(12, 0x1053)
ADDED_QUBITS = 30
PIVOT_FLAG_INDICES = (27, 28, 29)


def pivot_code_from_state(state_key, field):
    """Closed-form inverse from packed BM state to (a,r,t,u) plus pivot flags."""
    coefficients, backup, linear, shift, last = state_key
    if (linear, shift) == (1, 4):
        r = coefficients[0] if coefficients else 0
        r2 = field.mul(r, r)
        return (last, r, r2, field.mul(r2, r)), (0, 0, 0)
    if (linear, shift) == (3, 1):
        r = coefficients[0]
        w = coefficients[2]
        a = field.mul(last, field.inv(w))
        r2 = field.mul(r, r)
        return (a, r, r2, field.mul(r2, r) ^ w), (0, 0, 0)
    if (linear, shift) == (2, 2):
        r = backup[0] if backup else 0
        c1 = coefficients[0] if coefficients else 0
        c2 = coefficients[1] if len(coefficients) > 1 else 0
        alpha = c1 ^ r
        q = c2 ^ field.mul(alpha, r)
        w = field.mul(alpha, q)
        a = field.mul(last, field.inv(q))
        r2 = field.mul(r, r)
        return (a, r, q ^ r2, w ^ field.mul(r2, r)), (0, 0, 0)
    if (linear, shift) == (2, 3):
        c1 = coefficients[0] if coefficients else 0
        c2 = coefficients[1] if len(coefficients) > 1 else 0
        return (last, 0, c1, c2 ^ field.mul(c1, c1)), (1, 0, 0)
    if (linear, shift) == (3, 2):
        c1 = coefficients[0] if coefficients else 0
        return (last, 0, 0, c1), (1, 1, 0)
    if (linear, shift) == (4, 1):
        return (last, 0, 0, 0), (1, 1, 1)
    if (linear, shift) == (0, 5):
        return (0, 0, 0, 0), (1, 1, 1)
    raise ValueError(f"unsupported packed BM state {(linear, shift)}")


def controlled_swap(builder, control, left, right):
    for a, b in zip(left, right):
        builder.cx(a, b)
        builder.ccx(control, b, a)
        builder.cx(a, b)


def controlled_mul_xor(builder, left, right, target, control, scratch):
    """XOR left*right into target under control, with one clean bit."""
    assert len(left) == len(right) == len(target) == 12
    for mask, output_vector in ar.tensor(12):
        indices = list(ar.bits(mask))
        pivot_index = indices[0]
        x, y = left[pivot_index], right[pivot_index]
        for index in indices[1:]:
            builder.cx(left[index], x)
            builder.cx(right[index], y)
        builder.ccx(x, y, scratch)
        for index in ar.bits(output_vector):
            builder.ccx(scratch, control, target[index])
        builder.ccx(x, y, scratch)
        for index in reversed(indices[1:]):
            builder.cx(right[index], y)
            builder.cx(left[index], x)


def build_decoder():
    builder = km.CircuitBuilder()
    words = [builder.alloc_qubits(12) for _ in range(4)]
    added = builder.alloc_qubits(ADDED_QUBITS)
    pivot_flags = [added[index] for index in PIVOT_FLAG_INDICES]
    product_scratch = added[26]
    peak_forward = 0
    peak_reverse = 0

    # For each trailing ratio Rj, use a temporary field word for a*Rj. Once
    # the factor a is streamed to 1/a, the old ratio is erased by XORing
    # (a*Rj)/a into it. The inverse stream is then reversed to restore a.
    for word_index, flag in zip((1, 2, 3), pivot_flags):
        builder.x(flag)  # transform only when this word is after the pivot
        control = flag
        temporary_product = added[:12]
        controlled_mul_xor(
            builder, words[0], words[word_index], temporary_product,
            control, product_scratch,
        )

        forward_work = ds.BorrowedScratchBuilder(
            builder, list(added[12:25])
        )
        transcript = lw.inverse_stream_forward(forward_work, words[0])
        peak_forward = max(peak_forward, forward_work.peak_in_use)
        forward_work.assert_released()

        controlled_swap(builder, control, words[word_index], temporary_product)
        controlled_mul_xor(
            builder, words[word_index], words[0], temporary_product,
            control, product_scratch,
        )

        reverse_work = ds.BorrowedScratchBuilder(builder, list(added[:22]))
        ar.inverse_inplace_reverse(reverse_work, words[0], transcript)
        peak_reverse = max(peak_reverse, reverse_work.peak_in_use)
        reverse_work.assert_released()
        builder.x(flag)

    # Move a across the leading zero fields. A zero pivot value (all-zero
    # prefix) is unaffected by the same flag-controlled swaps.
    for index, flag in enumerate(pivot_flags):
        controlled_swap(builder, flag, words[index], words[index + 1])

    # The flags mean [S0=0], [S0=S1=0], [S0=S1=S2=0]. Compute those
    # conjunctions from the decoded prefix to clear the code flags.
    zero_flags = added[24:27]
    for index, target in enumerate(zero_flags):
        pivot.zero_xor(builder, words[index], target, added[:11])
    builder.cx(zero_flags[0], pivot_flags[0])
    builder.ccx(zero_flags[0], zero_flags[1], pivot_flags[1])
    builder.ccx(zero_flags[0], zero_flags[1], added[23])
    builder.ccx(added[23], zero_flags[2], pivot_flags[2])
    builder.ccx(zero_flags[0], zero_flags[1], added[23])
    for index, target in enumerate(zero_flags):
        pivot.zero_xor(builder, words[index], target, added[:11])

    circuit = km.Circuit() + builder.finish_circuit()
    return circuit, words, added, peak_forward, peak_reverse


def main() -> None:
    circuit, words, added, peak_forward, peak_reverse = build_decoder()
    circuit.to_file(str(KMB), format="kmb")

    embedding_root = next(
        value for value in range(FIELD.order)
        if FIELD.mul(value, value) ^ value ^ 1 == 0
    )
    embedding = (0, 1, embedding_root, embedding_root ^ 1)
    gf4_prefixes = list(itertools.product(range(4), repeat=4))
    embedded = [tuple(embedding[value] for value in row) for row in gf4_prefixes]
    rng = random.Random(4042026)
    gf12_prefixes = [
        (0, 0, 0, 0), (0, 0, 0, 1), (0, 0, 1, 0), (0, 1, 0, 0),
        (1, 0, 0, 0), (0, 4095, 1, 2), (4095, 0, 123, 456),
        (4095, 4095, 4095, 4095),
    ]
    gf12_prefixes.extend(
        tuple(rng.randrange(FIELD.order) for _ in range(4)) for _ in range(504)
    )
    prefixes = np.asarray(embedded + gf12_prefixes, dtype=np.uint16)
    encoded, encoded_flags = pivot.encode_values(prefixes, FIELD)
    inverse_formula_matches = 0
    for prefix, expected_code, expected_flags in zip(prefixes, encoded, encoded_flags):
        state_key = formulas.bm.bm_prefix_states(
            tuple(int(value) for value in prefix), FIELD
        )[-1].key()
        code, flags = pivot_code_from_state(state_key, FIELD)
        assert code == tuple(int(value) for value in expected_code)
        assert flags == tuple(int(value) for value in expected_flags)
        inverse_formula_matches += 1

    simulator = km.Simulator(batch_size=len(prefixes), seed=4042026,
                             debug_print=False, counting_operations=True)
    simulator.use_same_registers_as(circuit)
    input_wires = km.array([qubit for word in words for qubit in word])
    flag_wires = km.array([added[index] for index in PIVOT_FLAG_INDICES])
    simulator.write_across_shots(input_wires, ds.words_to_bits(encoded))
    simulator.write_across_shots(flag_wires, encoded_flags.astype(bool).T)
    simulator.do(circuit)
    actual_prefixes = ds.bits_to_words(simulator.read_across_shots(input_wires))
    actual_added = np.asarray(simulator.read_across_shots(added), dtype=np.uint8).T
    phase_flips = int(np.count_nonzero(simulator.read_phase_flipped_across_shots()))

    classical_roundtrip = pivot.decode_values(encoded, encoded_flags, FIELD)
    assert np.array_equal(classical_roundtrip, prefixes)
    assert np.array_equal(actual_prefixes, prefixes)
    assert not np.any(actual_added)
    assert phase_flips == 0

    with KMB.open("rb") as source:
        digest = hashlib.file_digest(source, "sha256").hexdigest()
    receipt = {
        "experiment": "exp-406-pivot-code-decoder",
        "status": "PASS_INPLACE_ALL_DOMAIN_PIVOT_CODE_DECODER_Q78",
        "scope": "In-place decode from Exp-393's all-domain pivot-ratio code to the original four-symbol prefix, clearing all three pivot flags and every other added wire.",
        "algorithm": [
            "for each trailing ratio, compute a*Rj into a 12-bit temporary under the not-after-pivot control",
            "stream the pivot value a in place to 1/a using 13 borrowed clean qubits",
            "swap the product into its output word and erase the old ratio with (a*Rj)/a",
            "reverse the streamed inverse using 22 borrowed clean qubits",
            "move a across the leading zero words according to pivot flags, then recompute zero predicates to erase those flags",
        ],
        "bm_state_to_pivot_code_formula_bridge": {
            "L1_shift4": "a=last; r=C1; t=r^2; u=r^3; flags=000",
            "L3_shift1": "r=C1; w=C3; a=last/w; t=r^2; u=r^3+w; flags=000",
            "L2_shift2": "r=B1; alpha=C1+r; q=C2+alpha*r; w=alpha*q; a=last/q; t=q+r^2; u=w+r^3; flags=000",
            "L2_shift3": "a=last; t=C1; u=C2+C1^2; flags=100",
            "L3_shift2": "a=last; u=C1; flags=110",
            "L4_shift1": "a=last; flags=111",
            "L0_shift5": "a=0; flags=111",
        },
        "resources": {
            "peak_qubits": int(circuit.num_qubits),
            "fits_78_qubit_target": int(circuit.num_qubits) <= 78,
            "prefix_bits": 48,
            "added_qubits": ADDED_QUBITS,
            "peak_streamed_inverse_forward_borrowed_qubits": peak_forward,
            "peak_streamed_inverse_reverse_borrowed_qubits": peak_reverse,
            "static_paid_toffolis": int(circuit.operation_statistics().num_toffoli_like),
            "dynamic_paid_toffolis_over_samples": int(simulator.operation_statistics().num_toffoli_like),
            "kmb": KMB.name,
            "sha256": digest,
        },
        "verification": {
            "GF4_exhaustive_embedded_prefixes": len(embedded),
            "GF2_12_prefixes": len(gf12_prefixes),
            "BM_state_to_pivot_code_formula_matches": inverse_formula_matches,
            "quantum_decoded_prefixes_match": True,
            "classical_pivot_code_roundtrip_match": True,
            "all_added_wires_clean": True,
            "phase_flips": phase_flips,
        },
        "limitation": "This is the final decoder stage for pivot-ratio code, not the BM-state-to-pivot-code conversion. It provides an independent low-width route only when a preceding stage can map BM state to this code.",
    }
    RECEIPT.write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(receipt, indent=2))


if __name__ == "__main__":
    main()
