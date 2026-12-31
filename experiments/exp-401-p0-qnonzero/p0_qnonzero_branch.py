"""Rewrite the p=0, q!=0 pivot-ratio branch to packed BM state at Q=78."""
from __future__ import annotations

import hashlib
import json
import random
import sys
from pathlib import Path

import numpy as np


ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parent
KMB = OUT / "p0_qnonzero_branch.kmb"
RECEIPT = OUT / "result.json"
EXP393 = ROOT / "experiments/exp-393-dqi-state-oracle"
sys.path.insert(0, str(ROOT / "src/dqi/pro_q2_897/exp/arithmetic"))
import kickmix as km

sys.modules["circ"] = km
import field as ar
sys.path.insert(0, str(EXP393))
sys.path.insert(0, str(ROOT / "experiments/exp-045"))
import division_schedule as ds
import pivot_ratio_code_q78 as pivot
import pivot_to_bm_state as formulas
from bm_state_model import GF2Field


FIELD = GF2Field(12, 0x1053)
ADDED_QUBITS = 30
WORKSPACE = 22


def controlled_product_xor(builder, left, right, target, scratch):
    work = ds.BorrowedScratchBuilder(builder, [scratch])
    ar.mul_xor(work, left, right, target)
    work.assert_released()
    return work.peak_in_use


def branch_circuit():
    builder = km.CircuitBuilder()
    words = [builder.alloc_qubits(12) for _ in range(4)]
    added = builder.alloc_qubits(ADDED_QUBITS)
    workspace = added[:WORKSPACE]
    pivot_flags = km.array([added[27], added[28], added[29]])

    # Start from Exp-393's all-domain pivot-ratio code. This branch assumes
    # S0 != 0, so each pivot denominator is nonzero.
    peak_division = 0
    for numerator_index, flag_index in zip((1, 2, 3), (27, 28, 29)):
        peak_division = max(
            peak_division,
            pivot.guarded_ratio(
                builder, words[numerator_index], words[0], added[flag_index], workspace
            ),
        )

    # With code (a,r,t,u), form q=t+r^2 and w=u+r^3 in place.
    temporary_square = added[:12]
    square = ar.square_columns(12)
    ar.linear_xor(builder, words[1], temporary_square, square)
    ar.linear_xor(builder, words[1], words[2], square)
    controlled_product_xor(
        builder, words[1], temporary_square, words[3], added[24]
    )
    ar.linear_xor(builder, words[1], temporary_square, square)

    # alpha=w/q. The branch domain has q!=0, and the divider reuses 22 wires.
    peak_division = max(
        peak_division,
        ds.divide_in_place(builder, words[3], words[2], workspace),
    )

    # First form C2=q+alpha*r in q's slot, then recover q by undoing the
    # product. Stream q^-1 in place and divide a by q^-1 to form last=a*q.
    peak_product = controlled_product_xor(
        builder, words[3], words[1], words[2], added[24]
    )
    peak_product = max(
        peak_product,
        controlled_product_xor(builder, words[3], words[1], words[2], added[24]),
    )

    inverse_work = ds.BorrowedScratchBuilder(builder, list(workspace))
    inverse_transcript = ds.lw.inverse_stream_forward(inverse_work, words[2])
    peak_inverse = inverse_work.peak_in_use
    inverse_work.assert_released()

    peak_division = max(
        peak_division,
        ds.divide_in_place(builder, words[0], words[2], workspace),
    )

    inverse_restore_work = ds.BorrowedScratchBuilder(builder, list(workspace))
    ar.inverse_inplace_reverse(inverse_restore_work, words[2], inverse_transcript)
    peak_inverse = max(peak_inverse, inverse_restore_work.peak_in_use)
    inverse_restore_work.assert_released()

    # Restore C2, then C1=r+alpha. The four live words now hold
    # (last, B1, C2, C1), a reversible permutation of the branch inputs.
    peak_product = max(
        peak_product,
        controlled_product_xor(builder, words[3], words[1], words[2], added[24]),
    )
    builder.cx(words[1], words[3])

    # Repack into Exp-393's canonical state slots: C1,C2,0,0; B1; last.
    for source, target in zip(words[0], added[12:24]):
        builder.swap(source, target)
    for source, target in zip(words[1], added[:12]):
        builder.swap(source, target)
    for source, target in zip(words[0], words[3]):
        builder.swap(source, target)
    for source, target in zip(words[1], words[2]):
        builder.swap(source, target)
    builder.x(added[25])  # L=2
    builder.x(added[28])  # shift=2

    circuit = km.Circuit() + builder.finish_circuit()
    return circuit, words, added, max(peak_division, peak_product, peak_inverse)


def make_prefixes(count: int = 64) -> np.ndarray:
    rng = random.Random(4012026)
    params = [
        (1, 0, 1, 0),
        (4095, 4095, 1, 4095),
        (17, 0, 4095, 0),
        (4094, 1234, 4095, 1),
    ]
    params.extend(
        (rng.randrange(1, FIELD.order), rng.randrange(FIELD.order),
         rng.randrange(1, FIELD.order), rng.randrange(FIELD.order))
        for _ in range(count - len(params))
    )

    prefixes = []
    for a, r, q, w in params:
        r2 = FIELD.mul(r, r)
        r3 = FIELD.mul(r2, r)
        t = q ^ r2
        u = w ^ r3
        prefixes.append((a, FIELD.mul(a, r), FIELD.mul(a, t), FIELD.mul(a, u)))
    return np.asarray(prefixes, dtype=np.uint16)


def decode_state(words: np.ndarray, extra: np.ndarray) -> tuple:
    coefficients = [int(words[0]), int(words[1])]
    while coefficients and coefficients[-1] == 0:
        coefficients.pop()
    backup = int(extra[:12].dot(np.uint16(1) << np.arange(12, dtype=np.uint16)))
    last = int(extra[12:24].dot(np.uint16(1) << np.arange(12, dtype=np.uint16)))
    linear = int(extra[24]) | (int(extra[25]) << 1) | (int(extra[26]) << 2)
    shift = int(extra[27]) | (int(extra[28]) << 1) | (int(extra[29]) << 2)
    return tuple(coefficients), ((backup,) if backup else ()), linear, shift, last


def decode_prefix(state: tuple) -> tuple[int, int, int, int]:
    coefficients, backup, linear, shift, last = state
    assert linear == shift == 2
    c1 = coefficients[0] if coefficients else 0
    c2 = coefficients[1] if len(coefficients) > 1 else 0
    r = backup[0] if backup else 0
    alpha = c1 ^ r
    q = c2 ^ FIELD.mul(alpha, r)
    if q == 0:
        raise AssertionError("branch decoder recovered q=0")
    a = FIELD.mul(last, FIELD.inv(q))
    w = FIELD.mul(alpha, q)
    t = q ^ FIELD.mul(r, r)
    u = w ^ FIELD.mul(FIELD.mul(r, r), r)
    return a, FIELD.mul(a, r), FIELD.mul(a, t), FIELD.mul(a, u)


def main() -> None:
    circuit, words, added, peak_borrowed_workspace = branch_circuit()
    circuit.to_file(str(KMB), format="kmb")

    prefixes = make_prefixes()
    encoded, flags = pivot.encode_values(prefixes, FIELD)
    for code, flag in zip(encoded, flags):
        assert tuple(int(x) for x in flag) == (0, 0, 0)
        a, r, t, u = (int(x) for x in code)
        q = int(t) ^ FIELD.mul(int(r), int(r))
        assert q != 0

    expected_words = np.zeros_like(encoded)
    expected_extra = np.zeros((len(prefixes), ADDED_QUBITS), dtype=np.uint8)
    expected_states = []
    for i, (prefix, code, flag) in enumerate(zip(prefixes, encoded, flags)):
        state = formulas.packed_state_from_pivot(code, flag, FIELD)
        expected_states.append(state)
        coeffs, backup, linear, shift, last = state
        expected_words[i, :len(coeffs)] = coeffs
        if backup:
            for bit in range(12):
                expected_extra[i, bit] = (backup[0] >> bit) & 1
        for bit in range(12):
            expected_extra[i, 12 + bit] = (last >> bit) & 1
        for bit in range(3):
            expected_extra[i, 24 + bit] = (linear >> bit) & 1
            expected_extra[i, 27 + bit] = (shift >> bit) & 1

    simulator = km.Simulator(batch_size=len(prefixes), seed=4012026,
                             debug_print=False, counting_operations=True)
    simulator.use_same_registers_as(circuit)
    input_wires = km.array([qubit for word in words for qubit in word])
    simulator.write_across_shots(input_wires, ds.words_to_bits(prefixes))
    simulator.do(circuit)
    actual_words = ds.bits_to_words(simulator.read_across_shots(input_wires))
    actual_extra = np.asarray(simulator.read_across_shots(added), dtype=np.uint8).T
    phase_flips = int(np.count_nonzero(simulator.read_phase_flipped_across_shots()))

    assert np.array_equal(actual_words, expected_words)
    assert np.array_equal(actual_extra, expected_extra)
    assert phase_flips == 0

    state_matches = 0
    roundtrip_matches = 0
    for i, prefix in enumerate(prefixes):
        actual_state = decode_state(actual_words[i], actual_extra[i])
        modeled_state = formulas.bm.bm_prefix_states(prefix, FIELD)[-1].key()
        assert actual_state == modeled_state
        state_matches += 1
        roundtrip_matches += int(decode_prefix(actual_state) == tuple(int(x) for x in prefix))
    assert roundtrip_matches == len(prefixes)

    with KMB.open("rb") as source:
        digest = hashlib.file_digest(source, "sha256").hexdigest()
    receipt = {
        "experiment": "exp-401-p0-qnonzero",
        "status": "PASS_P0_QNONZERO_BM_STATE_REWRITE_Q78",
        "scope": "Branch-domain rewrite from Exp-393's pivot-ratio code when p=0 and q!=0. Other pivot/BM branches are outside this circuit's semantic promise.",
        "branch": {
            "input_code": "(a,r,t,u), with q=t+r^2!=0 and w=u+r^3",
            "derived": "alpha=w/q",
            "output_state": "C1=r+alpha; C2=q+alpha*r; B1=r; L=2; shift=2; last=a*q",
            "reversible_field_word_layout_before_repack": "(last,B1,C2,C1)",
            "final_layout": "words=(C1,C2,0,0); added[0:12]=B1; added[12:24]=last; metadata=(L=2,shift=2)",
            "inverse": "alpha=C1+B1; q=C2+alpha*B1; a=last/q; w=alpha*q; recover t=q+r^2 and u=w+r^3",
        },
        "resources": {
            "peak_qubits": int(circuit.num_qubits),
            "fits_78_qubit_target": int(circuit.num_qubits) <= 78,
            "prefix_bits": 48,
            "added_qubits": ADDED_QUBITS,
            "peak_borrowed_workspace": peak_borrowed_workspace,
            "static_paid_toffolis": int(circuit.operation_statistics().num_toffoli_like),
            "dynamic_paid_toffolis_over_samples": int(simulator.operation_statistics().num_toffoli_like),
            "kmb": KMB.name,
            "sha256": digest,
        },
        "verification": {
            "selected_p0_qnonzero_cases": len(prefixes),
            "classical_bm_state_matches": state_matches,
            "branch_decode_roundtrips": roundtrip_matches,
            "all_added_wires_match_packed_output": True,
            "phase_flips": phase_flips,
        },
        "limitations": [
            "This circuit is only semantically verified on the p=0, q!=0 branch; no off-branch identity extension is claimed.",
            "The 64 cases are deterministic samples, not an exhaustive GF(2^12) proof.",
            "The output follows the Exp-393 canonical BM-state register slots; integration with the remaining six branches is not implemented.",
        ],
    }
    RECEIPT.write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(receipt, indent=2))


if __name__ == "__main__":
    main()
