"""Reversible BM-state to pivot-code stage for the all-zero p=4 branch."""
from __future__ import annotations

import hashlib
import importlib.util
import json
import sys
from pathlib import Path

import numpy as np


ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parent
KMB = OUT / "p4_stage.kmb"
RECEIPT = OUT / "result.json"
P3_PATH = ROOT / "experiments/exp-407-bm-state-to-pivot-stage/p3_stage.py"
spec = importlib.util.spec_from_file_location("exp407_p3_stage_for_exp408", P3_PATH)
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


def controlled_swap(builder, control, left, right) -> None:
    builder.cx(left, right)
    builder.ccx(control, right, left)
    builder.cx(left, right)


def doubly_controlled_swap(builder, control_a, control_b, left, right, dirty) -> None:
    builder.cx(left, right)
    c3x_with_dirty_ancilla(
        builder, [control_a, control_b, right], left, dirty
    )
    builder.cx(left, right)


def c3x_with_dirty_ancilla(builder, controls, target, dirty) -> None:
    """Flip target under 3 controls, restoring an arbitrary dirty wire."""
    a, b, c = controls
    builder.ccx(a, b, dirty)
    builder.ccx(dirty, c, target)
    builder.ccx(a, b, dirty)
    builder.ccx(dirty, c, target)


def c4x_with_dirty_ancillas(builder, controls, target, dirty_pair) -> None:
    """Flip target under 4 controls, restoring both arbitrary dirty wires."""
    a, b, c, d = controls
    dirty1, dirty2 = dirty_pair
    c3x_with_dirty_ancilla(builder, [a, b, c], dirty1, dirty2)
    builder.ccx(dirty1, d, target)
    c3x_with_dirty_ancilla(builder, [a, b, c], dirty1, dirty2)
    builder.ccx(dirty1, d, target)


def build_stage():
    builder = km.CircuitBuilder()
    words = [builder.alloc_qubits(12) for _ in range(4)]
    added = builder.alloc_qubits(ADDED_QUBITS)
    last = added[12:24]
    linear = added[24:27]
    shift = added[27:30]

    # Among valid four-symbol BM states, shift-high is set for p=0 and p=4.
    # Swapping it with L0 under !L1 clears it only for p=4 and writes flag 0.
    builder.x(linear[1])
    controlled_swap(builder, linear[1], linear[0], shift[2])
    builder.x(linear[1])

    # The p=4 row now has L0=1 and shift-middle=0. The extra negative
    # shift-middle control excludes the L=3, shift=2 row, which would collide
    # under a single L0 control. A dirty B1 bit implements the Fredkin gate
    # without allocating a new qubit.
    builder.x(shift[1])
    doubly_controlled_swap(
        builder, linear[0], shift[1], linear[1], shift[0], added[2]
    )
    builder.x(shift[1])

    # After the two swaps, p=4 is uniquely (L0,L1,s0,s1)=(1,1,0,0).
    # Use a two-dirty-wire C4X decomposition to set flag 2 and clear last=1.
    # Both borrowed backup bits return to their exact input values.
    builder.x(shift[0])
    builder.x(shift[1])
    controls = [linear[0], linear[1], shift[0], shift[1]]
    dirty_pair = [added[0], added[1]]
    c4x_with_dirty_ancillas(builder, controls, linear[2], dirty_pair)
    c4x_with_dirty_ancillas(builder, controls, last[0], dirty_pair)
    builder.x(shift[1])
    builder.x(shift[0])

    return km.Circuit() + builder.finish_circuit(), words, added


def main() -> None:
    circuit, words, added = build_stage()
    circuit.to_file(str(KMB), format="kmb")

    prefixes, gf4_count, gf12_count = checked_prefixes()
    states = [bm.bm_prefix_states(prefix, FIELD)[-1].key() for prefix in prefixes]
    input_words = np.empty((len(states), 4), dtype=np.uint16)
    input_added = np.empty((len(states), ADDED_QUBITS), dtype=np.uint8)
    expected_words = np.empty_like(input_words)
    expected_added = np.empty_like(input_added)
    branch_counts = {"p4": 0, "off_branch_identity": 0}

    for index, state in enumerate(states):
        coefficients, backup, linear, shift, last = state
        packed_words, packed_added = state_register(state)
        input_words[index] = packed_words
        input_added[index] = packed_added
        branch = "p4" if (linear, shift) == (0, 5) else "off_branch_identity"
        branch_counts[branch] += 1
        if branch == "off_branch_identity":
            expected_words[index] = packed_words
            expected_added[index] = packed_added
            continue

        code, flags = exp406.pivot_code_from_state(state, FIELD)
        assert not coefficients and not backup and last == 1
        assert tuple(code) == (0, 0, 0, 0) and tuple(flags) == (1, 1, 1)
        expected_words[index] = code
        expected_added[index] = 0
        expected_added[index, 24:27] = flags

    simulator = km.Simulator(batch_size=len(states), seed=4082026,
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
                "branch": "p4" if (states[shot][2], states[shot][3]) == (0, 5)
                    else "off_branch",
                "actual_words": actual_words[shot].tolist(),
                "expected_words": expected_words[shot].tolist(),
                "actual_added": actual_added[shot].tolist(),
                "expected_added": expected_added[shot].tolist(),
            })
        print({"phase_flips": phase_flips})
    assert words_match and state_match and phase_flips == 0
    assert branch_counts["p4"] > 0 and int(circuit.num_qubits) <= 78

    with KMB.open("rb") as source:
        digest = hashlib.file_digest(source, "sha256").hexdigest()
    receipt = {
        "experiment": "exp-408-p4-bm-state-to-pivot-stage",
        "status": "PASS_REVERSIBLE_P4_BRANCH_STAGE",
        "scope": "Reversible p=4 branch stage that writes Exp-406 pivot-code words and flags in an intermediate register layout; every other checked BM state is left unchanged.",
        "interface_layout": {
            "pivot_code_words": "words[0:4]",
            "pivot_flag_register": "added[24:27] (former linear field)",
            "exp406_decoder_flag_register": "added[27:30]",
            "direct_exp406_composition": "requires reversible flag relocation; not tested",
        },
        "selector_cleanup": {
            "p4_selector_before_stage": "L=0, shift=5",
            "first_swap": "controlled by !L1; swap L0 with shift-high to write flag 0 and erase the selector on p4",
            "second_swap": "controlled by L0 and !shift-middle; a dirty B1 bit excludes L=3, shift=2 without extra width",
            "final_selector": "L0=1, L1=1, shift-low=0, shift-middle=0",
            "dirty_ancillas": "two B1 bits are borrowed by the C4X decomposition and restored exactly",
        },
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
            "p4_branch_matches_exp406_abstract_code_and_flags": words_match and state_match,
            "off_branch_BM_states_are_exact_identity": True,
            "borrowed_dirty_ancillas_restored": True,
            "all_other_added_wires_clean_on_transformed_branches": True,
            "phase_flips": phase_flips,
        },
        "limitation": "Only p=4 is implemented. Selectors are guaranteed only on the valid four-symbol BM-state subspace; arbitrary 78-bit strings are outside scope. This stage does not compose p=3 or implement p=0, p=1, or p=2.",
    }
    RECEIPT.write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(receipt, indent=2))


if __name__ == "__main__":
    main()
