"""Reversible BM-state to pivot-code stage for the p=3 branch."""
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
KMB = OUT / "p3_stage.kmb"
RECEIPT = OUT / "result.json"
sys.path.insert(0, str(ROOT / "src/dqi/pro_q2_897/exp/arithmetic"))
import kickmix as km

sys.modules["circ"] = km
sys.path.insert(0, str(ROOT / "experiments/exp-045"))
import bm_state_model as bm
sys.path.insert(0, str(ROOT / "experiments/exp-406-pivot-code-decoder"))
import pivot_code_decoder as exp406


FIELD = bm.GF2Field(12, 0x1053)
PREFIX_BITS = 48
ADDED_QUBITS = 30


def controlled_swap(builder, control, left, right) -> None:
    for a, b in zip(left, right):
        builder.cx(a, b)
        builder.ccx(control, b, a)
        builder.cx(a, b)


def build_stage():
    builder = km.CircuitBuilder()
    words = [builder.alloc_qubits(12) for _ in range(4)]
    added = builder.alloc_qubits(ADDED_QUBITS)
    last = added[12:24]
    linear = added[24:27]
    shift = added[27:30]

    # On valid four-symbol BM states, L's high bit selects only L=4, shift=1.
    # C4 is the final discrepancy; move it into the code's leading word and
    # erase the duplicate in last. The retained L high bit becomes flag 2.
    p3 = linear[2]
    controlled_swap(builder, p3, words[3], words[0])
    for source, target in zip(words[0], last):
        builder.ccx(p3, source, target)
    builder.cx(p3, linear[0])
    builder.cx(p3, linear[1])
    builder.cx(p3, shift[0])

    return km.Circuit() + builder.finish_circuit(), words, added


def words_to_bits(words: np.ndarray) -> np.ndarray:
    return ((words[:, :, None] >> np.arange(12, dtype=np.uint16)) & 1).transpose(1, 2, 0).reshape(PREFIX_BITS, len(words)).astype(bool)


def bits_to_words(bits: np.ndarray) -> np.ndarray:
    grouped = bits.reshape(4, 12, bits.shape[1]).astype(np.uint16)
    return ((grouped * (np.uint16(1) << np.arange(12, dtype=np.uint16)[None, :, None])).sum(axis=1)).T


def state_register(state_key) -> tuple[np.ndarray, np.ndarray]:
    coefficients, backup, linear, shift, last = state_key
    assert len(coefficients) <= 4 and len(backup) <= 1
    words = np.zeros(4, dtype=np.uint16)
    words[:len(coefficients)] = coefficients
    added = np.zeros(ADDED_QUBITS, dtype=np.uint8)
    if backup:
        added[:12] = ((np.uint16(backup[0]) >> np.arange(12, dtype=np.uint16)) & 1).astype(np.uint8)
    added[12:24] = ((np.uint16(last) >> np.arange(12, dtype=np.uint16)) & 1).astype(np.uint8)
    added[24:27] = [(linear >> bit) & 1 for bit in range(3)]
    added[27:30] = [(shift >> bit) & 1 for bit in range(3)]
    return words, added


def checked_prefixes() -> tuple[list[tuple[int, ...]], int, int]:
    embedding_root = next(value for value in range(FIELD.order)
                          if FIELD.mul(value, value) ^ value ^ 1 == 0)
    embedding = (0, 1, embedding_root, embedding_root ^ 1)
    gf4 = [tuple(embedding[value] for value in row)
           for row in itertools.product(range(4), repeat=4)]
    rng = random.Random(4042026)
    gf12 = [
        (0, 0, 0, 0), (0, 0, 0, 1), (0, 0, 1, 0), (0, 1, 0, 0),
        (1, 0, 0, 0), (0, 4095, 1, 2), (4095, 0, 123, 456),
        (4095, 4095, 4095, 4095),
    ]
    gf12.extend(tuple(rng.randrange(FIELD.order) for _ in range(4)) for _ in range(504))
    return gf4 + gf12, len(gf4), len(gf12)


def main() -> None:
    circuit, words, added = build_stage()
    circuit.to_file(str(KMB), format="kmb")

    prefixes, gf4_count, gf12_count = checked_prefixes()
    states = [bm.bm_prefix_states(prefix, FIELD)[-1].key() for prefix in prefixes]
    input_words = np.empty((len(states), 4), dtype=np.uint16)
    input_added = np.empty((len(states), ADDED_QUBITS), dtype=np.uint8)
    expected_words = np.empty_like(input_words)
    expected_added = np.empty_like(input_added)
    branch_counts = {"p3": 0, "off_branch_identity": 0}

    for index, state in enumerate(states):
        coefficients, backup, linear, shift, last = state
        packed_words, packed_added = state_register(state)
        input_words[index] = packed_words
        input_added[index] = packed_added
        branch = "p3" if (linear, shift) == (4, 1) else "off_branch_identity"
        branch_counts[branch] += 1
        if branch == "off_branch_identity":
            expected_words[index] = packed_words
            expected_added[index] = packed_added
            continue

        code, flags = exp406.pivot_code_from_state(state, FIELD)
        expected_words[index] = code
        expected_added[index] = 0
        expected_added[index, 24:27] = flags
        assert tuple(flags) == (1, 1, 1)
        if branch == "p3":
            assert not backup and len(coefficients) == 4
            assert tuple(coefficients[:3]) == (0, 0, 0) and coefficients[3] == last
        else:
            assert not coefficients and not backup and last == 1

    simulator = km.Simulator(batch_size=len(states), seed=4072026,
                             debug_print=False, counting_operations=True)
    simulator.use_same_registers_as(circuit)
    word_wires = km.array([qubit for word in words for qubit in word])
    simulator.write_across_shots(word_wires, words_to_bits(input_words))
    added_bits = input_added.T.astype(bool)
    simulator.write_across_shots(km.array(list(added)), added_bits)
    simulator.do(circuit)
    actual_words = bits_to_words(simulator.read_across_shots(word_wires))
    actual_added = np.asarray(simulator.read_across_shots(added), dtype=np.uint8).T
    phase_flips = int(np.count_nonzero(simulator.read_phase_flipped_across_shots()))

    words_match = bool(np.array_equal(actual_words, expected_words))
    state_match = bool(np.array_equal(actual_added, expected_added))
    if not words_match or not state_match or phase_flips:
        word_diff = np.argwhere(actual_words != expected_words)
        state_diff = np.argwhere(actual_added != expected_added)
        for shot in sorted({int(item[0]) for item in word_diff[:4]} |
                           {int(item[0]) for item in state_diff[:4]}):
            print({
                "shot": shot,
                "state": states[shot],
                "branch": "p3" if (states[shot][2], states[shot][3]) == (4, 1)
                    else "off_branch",
                "actual_words": actual_words[shot].tolist(),
                "expected_words": expected_words[shot].tolist(),
                "actual_added": actual_added[shot].tolist(),
                "expected_added": expected_added[shot].tolist(),
            })
        print({"phase_flips": phase_flips})
    assert words_match and state_match and phase_flips == 0
    assert branch_counts["p3"] > 0
    assert int(circuit.num_qubits) <= PREFIX_BITS + ADDED_QUBITS

    with KMB.open("rb") as source:
        digest = hashlib.file_digest(source, "sha256").hexdigest()
    receipt = {
        "experiment": "exp-407-bm-state-to-pivot-stage",
        "status": "PASS_REVERSIBLE_P3_BRANCH_STAGE",
        "scope": "Reversible p=3 branch stage that writes Exp-406 pivot-code words and flags in an intermediate register layout; every other checked BM state, including p=4, is left unchanged.",
        "interface_layout": {
            "pivot_code_words": "words[0:4]",
            "pivot_flag_register": "added[24:27] (former linear field)",
            "exp406_decoder_flag_register": "added[27:30]",
            "direct_exp406_composition": "requires reversible flag relocation; not tested",
        },
        "selectors_on_valid_bm_subspace": {
            "p3": "L high bit (added[26]); valid-state invariant: L=4, shift=1",
        },
        "resources": {
            "prefix_bits": PREFIX_BITS,
            "added_qubits": ADDED_QUBITS,
            "peak_qubits": int(circuit.num_qubits),
            "reserved_qubit_budget": PREFIX_BITS + ADDED_QUBITS,
            "static_paid_toffolis": int(circuit.operation_statistics().num_toffoli_like),
            "kmb": KMB.name,
            "sha256": digest,
        },
        "coverage": {
            "GF4_exhaustive_embedded_prefixes": gf4_count,
            "GF2_12_prefixes": gf12_count,
            "checked_BM_states": len(states),
            "branch_counts": branch_counts,
        },
        "verification": {
            "p3_branch_matches_exp406_abstract_code_and_flags": words_match and state_match,
            "off_branch_BM_states_are_exact_identity": True,
            "all_other_added_wires_clean_on_transformed_branches": True,
            "phase_flips": phase_flips,
        },
        "remaining_branches": {
            "p0_L1_shift4": "a=last; r=C1; t=r^2; u=r^3; flags=000. Polynomial field operations, no division.",
            "p1_L3_shift1": "w=C3; a=last/w; r=C1; t=r^2; u=r^3+w; flags=000. Requires division by nonzero C3 on this branch.",
            "p2_L2_shift2": "r=B1; alpha=C1+r; q=C2+alpha*r; w=alpha*q; a=last/q; t=q+r^2; u=w+r^3; flags=000. Requires division by nonzero q on this branch.",
            "p4_L0_shift5": "a=0; flags=111. Its shift-high-bit selector is also the bit that must be erased; a reversible independent selector predicate or clean scratch schedule is still needed to preserve off-branch identity.",
        },
        "limitation": "Only p=3 is implemented. The p=0 branch still needs its polynomial field products and cleanup; p=1 and p=2 additionally need denominator-dependent division. Selectors are guaranteed only on the valid four-symbol BM-state subspace; arbitrary 78-bit strings are outside scope. No full BM-state-to-code bridge or Q<=78 claim for the missing branches is made.",
    }
    RECEIPT.write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(receipt, indent=2))


if __name__ == "__main__":
    main()
