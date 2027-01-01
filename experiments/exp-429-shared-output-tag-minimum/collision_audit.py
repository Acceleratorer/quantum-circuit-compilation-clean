"""Measure cross-branch output collisions and the minimum shared tag ABI."""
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
KMB_SOURCES = {
    "p0": (
        ROOT / "experiments/exp-421-p0-selective-decoder-tail/p0_selective_tail.kmb",
        "a71c24e9183d2970ee7b13a6b01856c2e5ff96549d0db6be9cce8c776e2ceb36",
    ),
    "p1": (
        ROOT / "experiments/exp-423-p1-selective-decoder-tail/p1_selective_tail.kmb",
        "1b4842255d2348f9ad1b8e3d7a0e81b0df1c5f1bc6882afbee4838789be0879c",
    ),
    "p2": (
        ROOT / "experiments/exp-427-p2-quotient-cleanup/p2_quotient_cleanup.kmb",
        "e2eda79a323302bd12b6d2033adf176afe2b9f1991b443577c1e24d00ba06454",
    ),
    "p3_p4": (
        ROOT / "experiments/exp-418-p3-p4-composed-selective-decoder/p3_p4_composed_selective_decoder.kmb",
        "72e4d27e1366c90730c0257f05cefaca6e5c54e09dfae53e5fee89a980334c16",
    ),
}
ORDER = ("p0", "p1", "p2", "p3_p4")


def load_module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise ImportError(f"cannot load module from {path}")
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as source:
        for chunk in iter(lambda: source.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def state_key(words: np.ndarray, added: np.ndarray, row: int) -> tuple[int, ...]:
    return tuple(int(value) for value in words[row]) + tuple(
        int(value) for value in added[row]
    )


def main() -> None:
    p2mod = load_module(
        "exp429_p2_source",
        ROOT / "experiments/exp-427-p2-quotient-cleanup/p2_quotient_cleanup.py",
    )
    audit = load_module(
        "exp429_simulator",
        ROOT / "experiments/exp-428-p2-cross-output-audit/cross_output_audit.py",
    )
    corpus = p2mod.prepare_corpus()
    exp407, km = p2mod.exp407, p2mod.km
    states = corpus["states"]
    input_words, input_added = corpus["input_words"], corpus["input_added"]
    masks = {
        "p0": np.asarray([(state[2], state[3]) == (1, 4) for state in states]),
        "p1": np.asarray([(state[2], state[3]) == (3, 1) for state in states]),
        "p2": corpus["target_mask"],
        "p3_p4": np.asarray(
            [(state[2], state[3]) in {(4, 1), (0, 5)} for state in states]
        ),
    }

    circuits = {}
    receipts = {}
    outputs = {}
    phases = {}
    for name, (path, expected_hash) in KMB_SOURCES.items():
        actual_hash = sha256(path)
        if actual_hash != expected_hash:
            raise RuntimeError(f"{name} KMB hash mismatch: {actual_hash}")
        circuit = km.Circuit.from_file(str(path), format="kmb")
        if int(circuit.num_qubits) != 78:
            raise RuntimeError(f"{name} KMB uses Q={circuit.num_qubits}, expected Q=78")
        circuits[name] = circuit
        out_words, out_added, phase, _ = audit.simulate(
            km, exp407, circuit, input_words, input_added, 4292026
        )
        outputs[name] = (out_words, out_added)
        phases[name] = phase
        receipts[name] = {
            "path": str(path.relative_to(ROOT)),
            "sha256": actual_hash,
            "num_qubits": int(circuit.num_qubits),
            "target_rows": int(np.count_nonzero(masks[name])),
            "target_phase_flips": int(np.count_nonzero(phase[masks[name]])),
        }

    class_groups = {}
    duplicate_groups = {}
    for name in ORDER:
        groups: dict[tuple[int, ...], list[int]] = {}
        for row in np.flatnonzero(masks[name]):
            groups.setdefault(state_key(*outputs[name], int(row)), []).append(int(row))
        class_groups[name] = groups
        duplicate_groups[name] = [rows for rows in groups.values() if len(rows) > 1]

    collision_matrix = {}
    collision_edges = []
    output_rows = []
    for name in ORDER:
        for row in np.flatnonzero(masks[name]):
            output_rows.append((name, int(row), state_key(*outputs[name], int(row))))
    for left_index, left in enumerate(ORDER):
        for right in ORDER[left_index + 1 :]:
            shared = set(class_groups[left]) & set(class_groups[right])
            pairs = [
                [left_row, right_row]
                for key in shared
                for left_row in class_groups[left][key]
                for right_row in class_groups[right][key]
            ]
            pairs.sort()
            collision_matrix[f"{left}/{right}"] = {
                "shared_output_states": len(shared),
                "row_pairs": pairs,
            }
            if shared:
                collision_edges.append([left, right])

    source_keys = [state_key(input_words, input_added, row) for row in range(len(states))]
    if any(
        len({source_keys[row] for row in rows}) != 1
        for groups in duplicate_groups.values()
        for rows in groups
    ):
        raise RuntimeError("a within-class output collision does not match duplicate BM inputs")
    input_groups: dict[tuple[int, ...], list[int]] = {}
    for row, key in enumerate(source_keys):
        input_groups.setdefault(key, []).append(row)
    output_input_collisions = {}
    for name in ORDER:
        shared = set(class_groups[name]) & set(input_groups)
        output_input_collisions[name] = {
            "shared_output_input_states": len(shared),
            "row_pairs": [
                [output_row, input_row]
                for key in shared
                for output_row in class_groups[name][key]
                for input_row in input_groups[key]
            ],
        }
    tag_setter_separability = {}
    for wire in (72, 74):
        reduced_inputs: dict[tuple[int, ...], list[int]] = {}
        for row, key in enumerate(source_keys):
            reduced_inputs.setdefault(key[:wire] + key[wire + 1 :], []).append(row)
        reduced_outputs: dict[tuple[int, ...], list[tuple[str, int]]] = {}
        for name in ORDER:
            for key, rows in class_groups[name].items():
                reduced = key[:wire] + key[wire + 1 :]
                reduced_outputs.setdefault(reduced, []).extend(
                    (name, row) for row in rows
                )
        shared = set(reduced_inputs) & set(reduced_outputs)
        tag_setter_separability[str(wire)] = {
            "target_rows_colliding_with_raw_inputs_without_tag_wire": sum(
                len(reduced_outputs[key]) * len(reduced_inputs[key]) for key in shared
            ),
            "shared_reduced_states": len(shared),
        }

    packed_outputs = []
    for name in ORDER:
        words, added = outputs[name]
        for row in np.flatnonzero(masks[name]):
            word_bits = ((words[row, :, None] >> np.arange(12, dtype=np.uint16)) & 1)
            packed_outputs.append(
                np.concatenate((word_bits.reshape(48), added[row])).astype(np.uint8)
            )
    packed_outputs = np.asarray(packed_outputs, dtype=np.uint8)

    pairwise = {}
    for index, upstream in enumerate(ORDER):
        for downstream in ORDER[index + 1 :]:
            combined = circuits[upstream] + circuits[downstream]
            out_words, out_added, phase, _ = audit.simulate(
                km, exp407, combined, input_words, input_added, 4292026
            )
            before_words, before_added = outputs[upstream]
            changed = ~(
                np.all(out_words == before_words, axis=1)
                & np.all(out_added == before_added, axis=1)
            )
            target = masks[upstream]
            pairwise[f"{upstream}->{downstream}"] = {
                "changed_upstream_target_rows": int(np.count_nonzero(changed & target)),
                "upstream_target_rows": int(np.count_nonzero(target)),
                "combined_phase_flips": int(np.count_nonzero(phase)),
                "upstream_target_phase_delta": int(
                    np.count_nonzero((phase ^ phases[upstream]) & target)
                ),
                "peak_qubits": int(combined.num_qubits),
            }

    one_bit_collision_colorings = [
        {name: int(bool(mask & (1 << index))) for index, name in enumerate(ORDER)}
        for mask in range(1 << len(ORDER))
        if all(
            bool(mask & (1 << ORDER.index(left)))
            != bool(mask & (1 << ORDER.index(right)))
            for left, right in collision_edges
        )
    ]
    output = {
        "experiment": "exp-429-shared-output-tag-minimum",
        "status": "STOP_MINIMUM_TWO_TAG_BITS",
        "scope": "Collision and ordered-pair composition audit for the four existing decoded-output classes; no tag circuit is built.",
        "corpus": {
            "rows": len(states),
            "classes": {name: int(np.count_nonzero(masks[name])) for name in ORDER},
            "unique_input_states": len(set(source_keys)),
            "target_output_rows": int(sum(np.count_nonzero(masks[name]) for name in ORDER)),
            "unique_target_output_states": len(set(key for _, _, key in output_rows)),
            "within_class_duplicate_output_groups": duplicate_groups,
        },
        "source_kmbs": receipts,
        "cross_class_collisions": collision_matrix,
        "one_bit_collision_colorings": one_bit_collision_colorings,
        "target_output_vs_raw_input_collisions": output_input_collisions,
        "tag_setter_separability": tag_setter_separability,
        "candidate_tag_wires": {
            "all_zero_across_target_outputs": np.flatnonzero(
                np.all(packed_outputs == 0, axis=0)
            ).astype(int).tolist(),
            "p2_residual_cleanup_global_wires": [72, 74, 75, 77],
            "proposed_decoded_guard_wire": 72,
            "proposed_p2_discriminator_wire": 74,
        },
        "ordered_pair_composition": pairwise,
        "minimum_invariant": {
            "bits": 2,
            "decoded_guard": "1 for every p0, p1, p2, and p3/p4 decoded output; 0 for raw BM states so later branch KMBs can skip completed outputs.",
            "p2_discriminator": "1 for p2 outputs and 0 for p0, p1, and p3/p4 outputs; required by the 6 p0/p2 and 18 p1/p2 output-state collisions.",
            "why_one_bit_fails": "A one-bit p2-vs-rest coloring can separate the cross-class output collisions, but it does not mark every decoded output for later decoders. A common decoded-output guard alone leaves the p0/p2 and p1/p2 collisions unresolved. The required ABI carries both independent invariants.",
            "why_no_third_class_bit_is_required": "p0, p1, and p3/p4 output-state sets are pairwise disjoint on this corpus; p2 is the only class that collides with them.",
            "implementation_note": "Both tag bits must be captured before each branch decoder erases its selector. This audit does not prove that the existing KMBs can emit or preserve the proposed tags.",
        },
        "limits": [
            "Computational-basis checks only on the 768-row corpus.",
            "No tag setter, cleanup prototype, decoder modification, or Kaggle submission was run.",
            "The separate Exp-428 wire-33 HMR phase conflict remains unresolved.",
        ],
    }
    (OUT / "result.json").write_text(json.dumps(output, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(output, indent=2))


if __name__ == "__main__":
    main()
