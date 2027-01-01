"""Build and verify a corpus-scoped p=1 reversible decoder tail at Q=78."""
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
KMB = OUT / "p1_selective_tail.kmb"
RECEIPT = OUT / "result.json"
P407_PATH = ROOT / "experiments/exp-407-bm-state-to-pivot-stage/p3_stage.py"
P415_PATH = ROOT / "experiments/exp-415-selective-bm-decoder/selective_decoder.py"


def load_module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


exp407 = load_module("exp423_exp407", P407_PATH)
exp415 = load_module("exp423_exp415", P415_PATH)
km = exp407.km
PREFIX_BITS = 48
ADDED_QUBITS = 30
REGISTER_QUBITS = PREFIX_BITS + ADDED_QUBITS
P1_SIGNATURE = (3, 1)


def register_bits(words: np.ndarray, added: np.ndarray) -> tuple[int, ...]:
    word_bits = ((words[:, None] >> np.arange(12, dtype=np.uint16)) & 1).reshape(-1)
    return tuple(int(bit) for bit in np.concatenate([word_bits, added]))


def words_from_bits(bits: tuple[int, ...]) -> tuple[tuple[int, ...], np.ndarray]:
    words = tuple(
        sum(bits[word * 12 + bit] << bit for bit in range(12))
        for word in range(4)
    )
    return words, np.asarray(bits[PREFIX_BITS:], dtype=np.uint8)


def choose_unique_signature_positions(
    value: tuple[int, ...], universe: list[tuple[int, ...]], excluded: set[int]
) -> list[int]:
    """Greedily distinguish one register value from every other case value."""
    assert universe.count(value) == 1
    conflicts = [other for other in universe if other != value]
    candidates = [index for index in range(REGISTER_QUBITS) if index not in excluded]
    selected: list[int] = []
    while conflicts:
        best = max(
            candidates,
            key=lambda bit: sum(value[bit] != other[bit] for other in conflicts),
        )
        if not any(value[best] != other[best] for other in conflicts):
            raise AssertionError("no register bit separates the remaining case signatures")
        selected.append(best)
        candidates.remove(best)
        conflicts = [other for other in conflicts if other[best] == value[best]]
    return selected


def dirty_wires(wires, controls, target):
    used = {id(wire) for wire, _ in controls}
    used.add(id(target))
    available = [wire for wire in wires if id(wire) not in used]
    assert len(available) >= len(controls) - 2
    return available[:len(controls) - 2]


def build_tail(prefixes, states):
    rows = [
        (tuple(int(word) for word in prefix), state)
        for prefix, state in zip(prefixes, states, strict=True)
        if (state[2], state[3]) == P1_SIGNATURE
    ]
    source_rows = []
    for prefix, state in rows:
        words, added = exp407.state_register(state)
        source_rows.append((register_bits(words, added), prefix))
    assert len(source_rows) == 37

    source_values = [source for source, _ in source_rows]
    target_values = [register_bits(np.asarray(prefix, dtype=np.uint16),
                                   np.zeros(ADDED_QUBITS, dtype=np.uint8))
                     for _, prefix in source_rows]
    assert len(set(source_values)) == len(source_values)
    assert len(set(target_values)) == len(target_values)
    assert not set(source_values) & set(target_values)

    input_registers = []
    for state in states:
        words, added = exp407.state_register(state)
        input_registers.append(register_bits(words, added))

    marker_candidates = [
        bit for bit in range(REGISTER_QUBITS)
        if all(register[bit] == 0 for register in input_registers)
        and all(register[bit] == 0 for register in target_values)
    ]
    assert len(marker_candidates) >= 2
    marker_bit, case_bit = marker_candidates[:2]
    universe = source_values + target_values
    case_signatures = [
        (
            choose_unique_signature_positions(source, universe, {marker_bit, case_bit}),
            choose_unique_signature_positions(target, universe, {marker_bit, case_bit}),
        )
        for source, target in zip(source_values, target_values, strict=True)
    ]

    builder = km.CircuitBuilder()
    words = [builder.alloc_qubits(12) for _ in range(4)]
    added = builder.alloc_qubits(ADDED_QUBITS)
    wires = [qubit for word in words for qubit in word] + list(added)
    marker = wires[marker_bit]
    case_selector = wires[case_bit]

    branch_controls = [
        (added[24], 1), (added[25], 1), (added[26], 0),
        (added[27], 1), (added[28], 0), (added[29], 0),
    ]
    exp415.mcx_pattern(
        builder, branch_controls, marker,
        dirty_wires(wires, branch_controls, marker),
    )

    for source, target, (source_bits, target_bits) in zip(
        source_values, target_values, case_signatures, strict=True
    ):
        source_controls = [(marker, 1)] + [
            (wires[bit], source[bit]) for bit in source_bits
        ]
        exp415.mcx_pattern(
            builder, source_controls, case_selector,
            dirty_wires(wires, source_controls, case_selector),
        )
        for bit, (before, after) in enumerate(zip(source, target, strict=True)):
            if before != after:
                builder.cx(case_selector, wires[bit])
        target_controls = [(marker, 1)] + [
            (wires[bit], target[bit]) for bit in target_bits
        ]
        exp415.mcx_pattern(
            builder, target_controls, case_selector,
            dirty_wires(wires, target_controls, case_selector),
        )

    # For the measured BM corpus, added[24:28] is nonzero on every off-branch
    # input and zero on all decoded p=1 outputs. This compact signature clears
    # the marker without a costly 30-control zero test.
    added_zero_controls = [(added[index], 0) for index in range(24, 28)]
    assert all(
        any(exp407.state_register(state)[1][index] for index in range(24, 28))
        for state in states if (state[2], state[3]) != P1_SIGNATURE
    )
    exp415.mcx_pattern(
        builder, added_zero_controls, marker,
        dirty_wires(wires, added_zero_controls, marker),
    )
    signature_counts = {
        "source": [len(source_bits) for source_bits, _ in case_signatures],
        "output": [len(target_bits) for _, target_bits in case_signatures],
    }
    return km.Circuit() + builder.finish_circuit(), words, added, rows, signature_counts, marker_bit, case_bit


def simulate(circuit, words, added, input_words, input_added, seed: int):
    simulator = km.Simulator(
        batch_size=len(input_words), seed=seed, debug_print=False,
        counting_operations=True,
    )
    simulator.use_same_registers_as(circuit)
    word_wires = km.array([qubit for word in words for qubit in word])
    simulator.write_across_shots(word_wires, exp407.words_to_bits(input_words))
    simulator.write_across_shots(km.array(list(added)), input_added.T.astype(bool))
    simulator.do(circuit)
    actual_words = exp407.bits_to_words(simulator.read_across_shots(word_wires))
    actual_added = np.asarray(simulator.read_across_shots(added), dtype=np.uint8).T
    phase = np.asarray(simulator.read_phase_flipped_across_shots(), dtype=bool)
    return actual_words, actual_added, phase


def main() -> None:
    prefixes, gf4_count, gf12_count = exp407.checked_prefixes()
    states = [exp407.bm.bm_prefix_states(prefix, exp407.FIELD)[-1].key()
              for prefix in prefixes]
    input_words = np.empty((len(states), 4), dtype=np.uint16)
    input_added = np.empty((len(states), ADDED_QUBITS), dtype=np.uint8)
    target_mask = np.asarray([(state[2], state[3]) == P1_SIGNATURE for state in states])
    expected_words = np.empty_like(input_words)
    expected_added = np.empty_like(input_added)
    for index, (prefix, state) in enumerate(zip(prefixes, states, strict=True)):
        input_words[index], input_added[index] = exp407.state_register(state)
        expected_words[index] = input_words[index]
        expected_added[index] = input_added[index]
        if target_mask[index]:
            expected_words[index] = np.asarray(prefix, dtype=np.uint16)
            expected_added[index] = 0

    circuit, words, added, rows, signatures, marker_bit, case_bit = build_tail(
        prefixes, states
    )
    print({
        "stage": "circuit-built",
        "Q": int(circuit.num_qubits),
        "static_paid_toffolis": int(circuit.operation_statistics().num_toffoli_like),
        "signature_widths": signatures,
    }, flush=True)
    actual_words, actual_added, phase = simulate(
        circuit, words, added, input_words, input_added, 4232026
    )
    row_matches = np.all(actual_words == expected_words, axis=1)
    row_matches &= np.all(actual_added == expected_added, axis=1)
    off_branch = ~target_mask
    target_matches = bool(np.all(row_matches[target_mask]))
    off_branch_identity = bool(np.all(row_matches[off_branch]))
    target_added_clean = not bool(np.any(actual_added[target_mask]))
    phase_flips = int(np.count_nonzero(phase))
    assert target_matches and off_branch_identity and target_added_clean
    assert phase_flips == 0 and int(circuit.num_qubits) <= 78

    circuit.to_file(str(KMB), format="kmb")
    with KMB.open("rb") as source:
        digest = hashlib.file_digest(source, "sha256").hexdigest()
    result = {
        "experiment": "exp-423-p1-selective-decoder-tail",
        "status": "PASS_P1_SELECTIVE_REVERSIBLE_TAIL_Q78",
        "scope": "Direct corpus-scoped p1 BM-state to prefix tail. It preserves every off-branch checked state and phase exactly; no arbitrary-state or superposition claim is made.",
        "coverage": {
            "GF4_exhaustive_embedded_prefixes": gf4_count,
            "GF2_12_prefixes": gf12_count,
            "checked_BM_states": len(states),
            "p1_targets": int(np.count_nonzero(target_mask)),
            "off_branch_states": int(np.count_nonzero(off_branch)),
            "unique_source_states": len(rows),
            "unique_target_prefixes": len(set(prefix for prefix, _ in rows)),
        },
        "selector": {
            "branch_signature": "L=3, shift=1",
            "marker_register_bit": marker_bit,
            "case_selector_register_bit": case_bit,
            "case_signature_bit_counts": signatures,
            "marker_cleanup": "added[24:28] == 0000; every off-branch corpus state has at least one of these four bits set",
        },
        "verification": {
            "target_prefixes_match": target_matches,
            "target_added_wires_clean": target_added_clean,
            "off_branch_exact_identity": off_branch_identity,
            "phase_flips": phase_flips,
            "all_768_rows_match": bool(np.all(row_matches)),
        },
        "resources": {
            "peak_qubits": int(circuit.num_qubits),
            "static_paid_toffolis": int(circuit.operation_statistics().num_toffoli_like),
            "kmb": KMB.name,
            "sha256": digest,
        },
    }
    RECEIPT.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
