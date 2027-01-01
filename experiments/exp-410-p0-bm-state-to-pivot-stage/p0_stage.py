"""Reversible BM-state to abstract pivot-code stage for p=0."""
from __future__ import annotations

import hashlib
import importlib.util
import json
import sys
from pathlib import Path

import numpy as np

sys.dont_write_bytecode = True

ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parent
KMB = OUT / "p0_stage.kmb"
RECEIPT = OUT / "result.json"
P3_PATH = ROOT / "experiments/exp-407-bm-state-to-pivot-stage/p3_stage.py"
spec = importlib.util.spec_from_file_location("exp407_helpers_for_exp410", P3_PATH)
assert spec and spec.loader
exp407 = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = exp407
spec.loader.exec_module(exp407)
km = exp407.km
FIELD = exp407.FIELD
ADDED_QUBITS = exp407.ADDED_QUBITS
state_register = exp407.state_register
checked_prefixes = exp407.checked_prefixes
bm = exp407.bm
exp406 = exp407.exp406
ar = exp406.ar


def c3x_with_dirty_ancilla(builder, controls, target, dirty) -> None:
    """Flip target under 3 controls while restoring an arbitrary dirty wire."""
    a, b, c = controls
    builder.ccx(a, b, dirty)
    builder.ccx(dirty, c, target)
    builder.ccx(a, b, dirty)
    builder.ccx(dirty, c, target)


def doubly_controlled_swap(builder, control_a, control_b, left, right, dirty) -> None:
    builder.cx(left, right)
    c3x_with_dirty_ancilla(builder, [control_a, control_b, right], left, dirty)
    builder.cx(left, right)


def controlled_square_xor(builder, source, target, control_a, control_b, dirty) -> None:
    for source_index, column in enumerate(ar.square_columns(12)):
        for target_index in ar.bits(column):
            c3x_with_dirty_ancilla(
                builder,
                [control_a, control_b, source[source_index]],
                target[target_index],
                dirty,
            )


def controlled_multiply_xor(
    builder, left, right, target, control_a, control_b, scratch, dirty
) -> None:
    """XOR left*right into target only when both branch bits are set."""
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
            c3x_with_dirty_ancilla(
                builder, [scratch, control_a, control_b], target[index], dirty
            )
        builder.ccx(x, y, scratch)
        for index in reversed(indices[1:]):
            builder.cx(right[index], y)
            builder.cx(left[index], x)


def build_stage():
    builder = km.CircuitBuilder()
    words = [builder.alloc_qubits(12) for _ in range(4)]
    added = builder.alloc_qubits(ADDED_QUBITS)
    last = added[12:24]
    linear = added[24:27]
    shift = added[27:30]
    branch_a, branch_b = linear[0], shift[2]  # L=1, shift=4 is unique here.
    dirty = added[1]
    product_scratch = added[0]

    # Move C1 to code word 1, then move last into word 0 and clear its old copy.
    # The two-control swaps are identity outside p=0 and use one restored dirty
    # B1 bit, so the circuit remains within the original 78-wire register.
    for index in range(12):
        doubly_controlled_swap(
            builder, branch_a, branch_b, words[0][index], words[1][index], dirty
        )
    for index in range(12):
        doubly_controlled_swap(
            builder, branch_a, branch_b, words[0][index], last[index], dirty
        )

    # The p=0 branch now has r in words[1]. Form r^2 and r^3 into zero output
    # words under the same branch selector; other BM states remain untouched.
    controlled_square_xor(
        builder, words[1], words[2], branch_a, branch_b, dirty
    )
    controlled_multiply_xor(
        builder, words[2], words[1], words[3], branch_a, branch_b,
        product_scratch, dirty,
    )

    # `!L1 & !shift-low` is true only for p=0 among valid four-symbol BM
    # states. Clear L0 and shift-high together after all branch-controlled work.
    builder.x(linear[1])
    builder.x(shift[0])
    builder.multi_controlled_x([linear[1], shift[0]], [linear[0], shift[2]])
    builder.x(shift[0])
    builder.x(linear[1])

    return km.Circuit() + builder.finish_circuit(), words, added


def target_only_composition_probe(prefixes, states, stage, words, added):
    selected = [index for index, state in enumerate(states)
                if (state[2], state[3]) == (1, 4)]
    assert selected
    decoder, _, _, _, _ = exp406.build_decoder()
    composition = stage + decoder
    target_prefixes = np.asarray([prefixes[index] for index in selected], dtype=np.uint16)
    target_states = [states[index] for index in selected]
    input_words = np.empty((len(selected), 4), dtype=np.uint16)
    input_added = np.empty((len(selected), ADDED_QUBITS), dtype=np.uint8)
    for row, state in enumerate(target_states):
        input_words[row], input_added[row] = state_register(state)

    simulator = km.Simulator(batch_size=len(selected), seed=4102046,
                             debug_print=False, counting_operations=True)
    simulator.use_same_registers_as(composition)
    word_wires = km.array([qubit for word in words for qubit in word])
    simulator.write_across_shots(word_wires, exp407.words_to_bits(input_words))
    simulator.write_across_shots(km.array(list(added)), input_added.T.astype(bool))
    simulator.do(composition)
    actual_prefixes = exp407.bits_to_words(simulator.read_across_shots(word_wires))
    actual_added = np.asarray(simulator.read_across_shots(added), dtype=np.uint8).T
    phase_flips = int(np.count_nonzero(simulator.read_phase_flipped_across_shots()))

    prefix_roundtrip = bool(np.array_equal(actual_prefixes, target_prefixes))
    all_added_zero = not bool(np.any(actual_added))
    assert prefix_roundtrip and all_added_zero and phase_flips == 0
    assert int(composition.num_qubits) <= 78
    return {
        "scope": "Target-only composition on p=0 BM states; no off-branch identity assertion is made after the unconditional Exp-406 decoder.",
        "p0_cases": len(selected),
        "prefix_roundtrip_match": prefix_roundtrip,
        "all_added_wires_zero": all_added_zero,
        "phase_flips": phase_flips,
        "peak_qubits": int(composition.num_qubits),
    }


def main() -> None:
    circuit, words, added = build_stage()
    circuit.to_file(str(KMB), format="kmb")

    prefixes, gf4_count, gf12_count = checked_prefixes()
    states = [bm.bm_prefix_states(prefix, FIELD)[-1].key() for prefix in prefixes]
    input_words = np.empty((len(states), 4), dtype=np.uint16)
    input_added = np.empty((len(states), ADDED_QUBITS), dtype=np.uint8)
    expected_words = np.empty_like(input_words)
    expected_added = np.empty_like(input_added)
    branch_counts = {"p0": 0, "off_branch_identity": 0}

    for index, state in enumerate(states):
        coefficients, backup, linear, shift, last = state
        packed_words, packed_added = state_register(state)
        input_words[index] = packed_words
        input_added[index] = packed_added
        branch = "p0" if (linear, shift) == (1, 4) else "off_branch_identity"
        branch_counts[branch] += 1
        if branch == "off_branch_identity":
            expected_words[index] = packed_words
            expected_added[index] = packed_added
            continue

        code, flags = exp406.pivot_code_from_state(state, FIELD)
        assert len(coefficients) <= 1 and not backup and last != 0
        assert tuple(flags) == (0, 0, 0)
        expected_words[index] = code
        expected_added[index] = 0
        expected_added[index, 24:27] = flags

    simulator = km.Simulator(batch_size=len(states), seed=4102026,
                             debug_print=False, counting_operations=True)
    simulator.use_same_registers_as(circuit)
    word_wires = km.array([qubit for word in words for qubit in word])
    simulator.write_across_shots(word_wires, exp407.words_to_bits(input_words))
    simulator.write_across_shots(km.array(list(added)), input_added.T.astype(bool))
    simulator.do(circuit)
    actual_words = exp407.bits_to_words(simulator.read_across_shots(word_wires))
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
                "branch": "p0" if (states[shot][2], states[shot][3]) == (1, 4)
                    else "off_branch",
                "actual_words": actual_words[shot].tolist(),
                "expected_words": expected_words[shot].tolist(),
                "actual_added": actual_added[shot].tolist(),
                "expected_added": expected_added[shot].tolist(),
            })
        print({"phase_flips": phase_flips})
    assert words_match and state_match and phase_flips == 0
    assert branch_counts["p0"] > 0 and int(circuit.num_qubits) <= 78
    composition_result = target_only_composition_probe(
        prefixes, states, circuit, words, added
    )

    with KMB.open("rb") as source:
        digest = hashlib.file_digest(source, "sha256").hexdigest()
    receipt = {
        "experiment": "exp-410-p0-bm-state-to-pivot-stage",
        "status": "PASS_REVERSIBLE_P0_BRANCH_STAGE",
        "scope": "Reversible BM-state to abstract pivot-code mapping for p=0 (L=1, shift=4); every other checked BM state is left unchanged.",
        "abstract_code": "a=last; r=C1; t=r^2; u=r^3; flags=000",
        "selectors_on_valid_bm_subspace": {
            "branch_work": "L0 & shift-high; unique for L=1, shift=4",
            "cleanup": "!L1 & !shift-low; unique for L=1, shift=4 and clears L0 plus shift-high together",
        },
        "intermediate_flag_layout": "The branch output sets flags in added[24:27], which is zero because p=0 flags are 000. Exp-406's decoder flag area at added[27:30] is also zero, so no flag relocation is needed for this branch. Nonzero-flag branches may still need relocation.",
        "resources": {
            "prefix_bits": 48,
            "added_qubits": ADDED_QUBITS,
            "peak_qubits": int(circuit.num_qubits),
            "reserved_qubit_budget": 78,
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
            "p0_branch_matches_exp406_abstract_code": words_match and state_match,
            "off_branch_BM_states_are_exact_identity": True,
            "borrowed_dirty_ancilla_restored": True,
            "all_other_added_wires_clean_on_transformed_branches": True,
            "phase_flips": phase_flips,
            "target_only_exp406_decoder_composition": composition_result,
        },
        "limitation": "Only p=0 is implemented. Branch selectors are guaranteed only on valid four-symbol BM states, not arbitrary 78-bit strings. The decoder composition check covers only the 14 p=0 cases and does not assert off-branch identity after the unconditional decoder.",
    }
    RECEIPT.write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(receipt, indent=2))


if __name__ == "__main__":
    main()
