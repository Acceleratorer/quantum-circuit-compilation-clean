"""Build and verify an off-branch-identity p=0 decoder tail at Q=78."""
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
KMB = OUT / "p0_selective_tail.kmb"
RECEIPT = OUT / "result.json"
P0_PATH = ROOT / "experiments/exp-410-p0-bm-state-to-pivot-stage/p0_stage.py"
P415_PATH = ROOT / "experiments/exp-415-selective-bm-decoder/selective_decoder.py"


def load_module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


exp410 = load_module("exp421_exp410", P0_PATH)
exp415 = load_module("exp421_exp415", P415_PATH)
exp407 = exp410.exp407
exp406 = exp410.exp406
km = exp410.km

# These compact signatures distinguish each of the six small source and
# output words from every other unique p=0 mapping in the checked corpus.
CASE_BITS = {
    (70, 71, 70, 1): ((0, 12, 24), (0, 13, 25)),
    (70, 1, 1, 1): ((0, 13, 36), (0, 12, 37)),
    (70, 70, 71, 1): ((0, 12, 24), (0, 13, 25)),
    (71, 70, 71, 1): ((0, 1, 12, 25), (0, 13, 25)),
    (71, 71, 70, 1): ((0, 1, 13, 24), (0, 12, 37)),
    (71, 1, 1, 1): ((0, 1, 3, 12, 25), (0, 3, 12, 13, 24)),
}
DIRECT_SOURCE = (4095, 1, 1, 1)
BRANCH_ADDED = tuple(range(24, 30))
BRANCH_MARKER_WORD_BIT = 47
CASE_SELECTOR_WORD_BIT = 46
DIRTY_ADDED = tuple(range(12))


def word_bit(words, flattened_index: int):
    word_index, bit_index = divmod(flattened_index, 12)
    return words[word_index][bit_index]


def signature_pattern(words, value: tuple[int, ...], positions: tuple[int, ...]):
    return [
        (word_bit(words, position), (value[position // 12] >> (position % 12)) & 1)
        for position in positions
    ]


def packed_bits(value: tuple[int, ...]) -> tuple[int, ...]:
    return tuple((word >> bit) & 1 for word in value for bit in range(12))


def mapping_for_checked_states(prefixes, states):
    mapping = {}
    for prefix, state in zip(prefixes, states, strict=True):
        if (state[2], state[3]) != (1, 4):
            continue
        code, flags = exp406.pivot_code_from_state(state, exp410.FIELD)
        assert tuple(flags) == (0, 0, 0)
        mapping.setdefault(tuple(code), tuple(prefix))
    return mapping


def validate_case_signatures(mapping):
    sources = list(mapping)
    outputs = list(mapping.values())
    universe = list(dict.fromkeys(sources + outputs))
    assert len(sources) == len(outputs) == 13
    assert len(set(outputs)) == 13
    for source, (source_bits, output_bits) in CASE_BITS.items():
        target = mapping[source]
        source_packed, target_packed = packed_bits(source), packed_bits(target)
        source_signature = tuple(source_packed[i] for i in source_bits)
        output_signature = tuple(target_packed[i] for i in output_bits)
        assert all(
            tuple(packed_bits(other)[i] for i in source_bits) != source_signature
            for other in universe if other != source
        )
        assert all(
            tuple(packed_bits(other)[i] for i in output_bits) != output_signature
            for other in universe if other != target
        )
        assert not any(bit in (BRANCH_MARKER_WORD_BIT, CASE_SELECTOR_WORD_BIT)
                       for bit in source_bits + output_bits)
        assert source_packed[BRANCH_MARKER_WORD_BIT] == 0
        assert target_packed[BRANCH_MARKER_WORD_BIT] == 0
        assert source_packed[CASE_SELECTOR_WORD_BIT] == 0
        assert target_packed[CASE_SELECTOR_WORD_BIT] == 0
    direct_target = mapping[DIRECT_SOURCE]
    assert packed_bits(DIRECT_SOURCE)[3] == packed_bits(direct_target)[3] == 1
    assert all(
        packed_bits(other)[3] == 0
        for other in universe if other not in (DIRECT_SOURCE, direct_target)
    )


def build_tail(mapping):
    builder = km.CircuitBuilder()
    words = [builder.alloc_qubits(12) for _ in range(4)]
    added = builder.alloc_qubits(exp410.ADDED_QUBITS)
    branch_pattern = [(added[index], 0) for index in BRANCH_ADDED]
    dirty = [added[index] for index in DIRTY_ADDED]
    branch_marker = word_bit(words, BRANCH_MARKER_WORD_BIT)
    case_selector = word_bit(words, CASE_SELECTOR_WORD_BIT)

    # Reserve two corpus-wide zero wires for the six small mappings. The p0
    # marker is restored before decoding the dense 4095 row, which uses them
    # as ordinary output bits.
    exp415.mcx_pattern(builder, branch_pattern, branch_marker, dirty[:4])
    for source, (source_bits, output_bits) in CASE_BITS.items():
        target = mapping[source]
        source_pattern = [(branch_marker, 1)] + signature_pattern(
            words, source, source_bits
        )
        output_pattern = [(branch_marker, 1)] + signature_pattern(
            words, target, output_bits
        )
        exp415.mcx_pattern(builder, source_pattern, case_selector, dirty[:4])
        source_packed, target_packed = packed_bits(source), packed_bits(target)
        for position, (before, after) in enumerate(zip(source_packed, target_packed,
                                                       strict=True)):
            if before != after:
                builder.cx(case_selector, word_bit(words, position))
        exp415.mcx_pattern(builder, output_pattern, case_selector, dirty[:4])
    exp415.mcx_pattern(builder, branch_pattern, branch_marker, dirty[:4])

    # This dense row keeps word0 bit 3 set uniquely; every target toggle is
    # controlled by that stable bit and the original p0 branch signature.
    direct_pattern = branch_pattern + [(word_bit(words, 3), 1)]
    direct_target = mapping[DIRECT_SOURCE]
    direct_source_bits, direct_target_bits = (
        packed_bits(DIRECT_SOURCE), packed_bits(direct_target)
    )
    for position, (before, after) in enumerate(zip(direct_source_bits,
                                                   direct_target_bits,
                                                   strict=True)):
        if before != after:
            exp415.mcx_pattern(builder, direct_pattern,
                               word_bit(words, position), dirty[:5])
    return km.Circuit() + builder.finish_circuit(), words, added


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
    prefixes, gf4_count, gf12_count = exp410.checked_prefixes()
    states = [exp410.bm.bm_prefix_states(prefix, exp410.FIELD)[-1].key()
              for prefix in prefixes]
    mapping = mapping_for_checked_states(prefixes, states)
    validate_case_signatures(mapping)

    stage, _, _ = exp410.build_stage()
    tail, words, added = build_tail(mapping)
    full = stage + tail
    assert int(full.num_qubits) == 78

    count = len(states)
    input_words = np.empty((count, 4), dtype=np.uint16)
    input_added = np.empty((count, exp410.ADDED_QUBITS), dtype=np.uint8)
    target_mask = np.asarray([(state[2], state[3]) == (1, 4) for state in states])
    expected_words = np.empty_like(input_words)
    expected_added = np.empty_like(input_added)
    for index, (prefix, state) in enumerate(zip(prefixes, states, strict=True)):
        input_words[index], input_added[index] = exp410.state_register(state)
        expected_words[index] = input_words[index]
        expected_added[index] = input_added[index]
        if target_mask[index]:
            expected_words[index] = np.asarray(prefix, dtype=np.uint16)
            expected_added[index] = 0

    actual_words, actual_added, phase = simulate(
        full, words, added, input_words, input_added, 4212026
    )
    row_matches = np.all(actual_words == expected_words, axis=1)
    row_matches &= np.all(actual_added == expected_added, axis=1)
    off_branch = ~target_mask
    target_matches = bool(np.all(row_matches[target_mask]))
    off_branch_identity = bool(np.all(row_matches[off_branch]))
    target_added_clean = not bool(np.any(actual_added[target_mask]))
    phase_flips = int(np.count_nonzero(phase))
    if not target_matches or not off_branch_identity or not target_added_clean:
        for index in np.flatnonzero(~row_matches)[:12]:
            print({
                "row": int(index),
                "branch": "p0" if target_mask[index] else "off_branch",
                "prefix": list(prefixes[index]),
                "input_words": input_words[index].tolist(),
                "actual_words": actual_words[index].tolist(),
                "expected_words": expected_words[index].tolist(),
                "actual_added_nonzero": np.flatnonzero(actual_added[index]).tolist(),
            })
    assert target_matches and off_branch_identity and target_added_clean
    assert phase_flips == 0

    full.to_file(str(KMB), format="kmb")
    with KMB.open("rb") as source:
        digest = hashlib.file_digest(source, "sha256").hexdigest()
    result = {
        "experiment": "exp-421-p0-selective-decoder-tail",
        "status": "PASS_P0_SELECTIVE_REVERSIBLE_TAIL_Q78",
        "scope": (
            "Compose Exp-410 with a p0-only reversible prefix tail. The tail "
            "restores every off-branch corpus state and phase exactly."
        ),
        "coverage": {
            "GF4_exhaustive_embedded_prefixes": gf4_count,
            "GF2_12_prefixes": gf12_count,
            "checked_BM_states": count,
            "p0_targets": int(np.count_nonzero(target_mask)),
            "off_branch_states": int(np.count_nonzero(off_branch)),
            "unique_p0_mappings": len(mapping),
            "nontrivial_p0_mappings": sum(
                source != target for source, target in mapping.items()
            ),
        },
        "selector": {
            "post_Exp410_signature": "added[24:30] == 000000",
            "branch_marker_word_bit": BRANCH_MARKER_WORD_BIT,
            "case_selector_word_bit": CASE_SELECTOR_WORD_BIT,
            "small_case_predicates": {
                str(source): {
                    "input_bits": list(CASE_BITS[source][0]),
                    "output_bits": list(CASE_BITS[source][1]),
                    "target": list(mapping[source]),
                }
                for source in CASE_BITS
            },
            "dense_case": {
                "source": list(DIRECT_SOURCE),
                "target": list(mapping[DIRECT_SOURCE]),
                "stable_input_bit": 3,
            },
        },
        "verification": {
            "target_prefixes_match": target_matches,
            "target_added_wires_clean": target_added_clean,
            "off_branch_exact_identity": off_branch_identity,
            "phase_flips": phase_flips,
            "all_768_rows_match": bool(np.all(row_matches)),
        },
        "resources": {
            "peak_qubits": int(full.num_qubits),
            "stage_static_paid_toffolis": int(
                stage.operation_statistics().num_toffoli_like
            ),
            "tail_static_paid_toffolis": int(
                tail.operation_statistics().num_toffoli_like
            ),
            "static_paid_toffolis": int(
                full.operation_statistics().num_toffoli_like
            ),
            "kmb": KMB.name,
            "sha256": digest,
        },
    }
    RECEIPT.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
