"""Audit Exp-427 p2 after the existing p0, p1, and p3/p4 decoder KMBs."""
from __future__ import annotations

import hashlib
import importlib.util
import json
import sys
from pathlib import Path

import numpy as np


ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parent
P2_SCRIPT = ROOT / "experiments/exp-427-p2-quotient-cleanup/p2_quotient_cleanup.py"
KMB_SOURCES = {
    "p0": (
        ROOT / "experiments/exp-421-p0-selective-decoder-tail/p0_selective_tail.kmb",
        "a71c24e9183d2970ee7b13a6b01856c2e5ff96549d0db6be9cce8c776e2ceb36",
        (1, 4),
    ),
    "p1": (
        ROOT / "experiments/exp-423-p1-selective-decoder-tail/p1_selective_tail.kmb",
        "1b4842255d2348f9ad1b8e3d7a0e81b0df1c5f1bc6882afbee4838789be0879c",
        (3, 1),
    ),
    "p3_p4": (
        ROOT / "experiments/exp-418-p3-p4-composed-selective-decoder/p3_p4_composed_selective_decoder.kmb",
        "72e4d27e1366c90730c0257f05cefaca6e5c54e09dfae53e5fee89a980334c16",
        None,
    ),
    "p2": (
        ROOT / "experiments/exp-427-p2-quotient-cleanup/p2_quotient_cleanup.kmb",
        "e2eda79a323302bd12b6d2033adf176afe2b9f1991b443577c1e24d00ba06454",
        (2, 2),
    ),
}
P3_P4_SIGNATURES = {(4, 1), (0, 5)}
P2_FLAG_BITS = (0, 1, 0, 0, 1, 0)
HMR_WIRE_INDEX = 33  # words[2][9]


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


def bits_for_rows(values: np.ndarray) -> np.ndarray:
    return ((values[:, None] >> np.arange(12, dtype=np.uint16)) & 1).reshape(len(values), -1)


def wire33(words: np.ndarray) -> np.ndarray:
    return ((words[:, 2] >> 9) & 1).astype(np.uint8)


def row_diff(before_words, before_added, after_words, after_added, row: int) -> dict:
    word_bits = []
    for word_index, changed in enumerate(before_words[row] ^ after_words[row]):
        word_bits.extend(
            word_index * 12 + bit for bit in range(12) if (int(changed) >> bit) & 1
        )
    added_bits = np.flatnonzero(before_added[row] != after_added[row]).astype(int).tolist()
    return {
        "row": row,
        "before_words": [int(value) for value in before_words[row]],
        "before_added_nonzero": np.flatnonzero(before_added[row]).astype(int).tolist(),
        "after_words": [int(value) for value in after_words[row]],
        "after_added_nonzero": np.flatnonzero(after_added[row]).astype(int).tolist(),
        "changed_word_bits": word_bits,
        "changed_added_bits": added_bits,
        "hmr_wire_33_before": int(wire33(before_words[row : row + 1])[0]),
        "hmr_wire_33_after": int(wire33(after_words[row : row + 1])[0]),
    }


def simulate(km, exp407, circuit, input_words, input_added, seed: int):
    simulator = km.Simulator(
        batch_size=len(input_words), seed=seed,
        debug_print=False, counting_operations=True,
    )
    simulator.use_same_registers_as(circuit)
    words_wires = km.array([km.q(index) for index in range(48)])
    added_wires = km.array([km.q(index) for index in range(48, 78)])
    simulator.write_across_shots(words_wires, exp407.words_to_bits(input_words))
    simulator.write_across_shots(added_wires, input_added.T.astype(bool))
    simulator.do(circuit)
    words = exp407.bits_to_words(simulator.read_across_shots(words_wires))
    added = np.asarray(simulator.read_across_shots(added_wires), dtype=np.uint8).T
    phase = np.asarray(simulator.read_phase_flipped_across_shots(), dtype=bool)
    return words, added, phase, int(simulator.operation_statistics().num_toffoli_like)


def main() -> None:
    p2mod = load_module("exp428_p2_source", P2_SCRIPT)
    corpus = p2mod.prepare_corpus()
    exp407 = p2mod.exp407
    km = p2mod.km

    circuits = {}
    source_receipt = {}
    for name, (path, expected_hash, _signature) in KMB_SOURCES.items():
        actual_hash = sha256(path)
        if actual_hash != expected_hash:
            raise RuntimeError(f"{name} KMB hash mismatch: {actual_hash}")
        circuit = km.Circuit.from_file(str(path), format="kmb")
        if int(circuit.num_qubits) != 78:
            raise RuntimeError(f"{name} KMB uses Q={circuit.num_qubits}, expected Q=78")
        circuits[name] = circuit
        source_receipt[name] = {
            "path": str(path.relative_to(ROOT)),
            "sha256": actual_hash,
            "num_qubits": int(circuit.num_qubits),
        }

    prefixes = corpus["prefixes"]
    states = corpus["states"]
    input_words = corpus["input_words"]
    input_added = corpus["input_added"]
    p2_target = corpus["target_mask"]
    n_rows = len(states)
    original_words = input_words.copy()
    original_added = input_added.copy()

    branch_masks = {
        "p0": np.asarray([(state[2], state[3]) == (1, 4) for state in states]),
        "p1": np.asarray([(state[2], state[3]) == (3, 1) for state in states]),
        "p3_p4": np.asarray([(state[2], state[3]) in P3_P4_SIGNATURES for state in states]),
    }
    assert int(p2_target.sum()) == 648
    assert sum(int(mask.sum()) for mask in branch_masks.values()) == 57

    output = {
        "experiment": "exp-428-p2-cross-output-audit",
        "status": "PENDING",
        "scope": "Apply the pinned p2 KMB after existing p0, p1, and p3/p4 KMBs on the 768-row BM corpus; no decoder is built.",
        "corpus": {
            "rows": n_rows,
            "gf4_embedded_prefixes": corpus["gf4_count"],
            "gf12_prefixes": corpus["gf12_count"],
            "p2_targets": int(p2_target.sum()),
            "p2_off_branch": int((~p2_target).sum()),
        },
        "source_kmbs": source_receipt,
        "wire_conflict_probe": {
            "p2_hmr_wire_index": HMR_WIRE_INDEX,
            "interpretation": "absolute wire 33 = words[2][9]; serial HMR is applied even when p2 selector is false",
        },
        "scenarios": {},
    }

    for name, upstream in ((key, circuits[key]) for key in branch_masks):
        prior_mask = branch_masks[name]
        combined = upstream + circuits["p2"]
        if int(combined.num_qubits) != 78:
            raise RuntimeError(f"{name}+p2 composition widened to Q={combined.num_qubits}")

        before_words, before_added, before_phase, upstream_dynamic = simulate(
            km, exp407, upstream, input_words, input_added, 4282026
        )
        after_words, after_added, phase, dynamic_total = simulate(
            km, exp407, combined, input_words, input_added, 4282026
        )

        expected_before_words = original_words.copy()
        expected_before_added = original_added.copy()
        expected_before_words[prior_mask] = np.asarray(prefixes, dtype=np.uint16)[prior_mask]
        expected_before_added[prior_mask] = 0
        upstream_matches = np.all(before_words == expected_before_words, axis=1)
        upstream_matches &= np.all(before_added == expected_before_added, axis=1)

        expected_after_words = before_words.copy()
        expected_after_added = before_added.copy()
        expected_after_words[p2_target] = corpus["expected_words"][p2_target]
        expected_after_added[p2_target] = corpus["expected_added"][p2_target]
        row_matches = np.all(after_words == expected_after_words, axis=1)
        row_matches &= np.all(after_added == expected_after_added, axis=1)

        prior_changed = prior_mask & ~(
            np.all(after_words == before_words, axis=1)
            & np.all(after_added == before_added, axis=1)
        )
        p2_match = bool(np.all(row_matches[p2_target]))
        prior_preserved = bool(np.all(row_matches[prior_mask]))
        other_off_branch = ~(prior_mask | p2_target)
        other_identity = bool(np.all(row_matches[other_off_branch]))
        phase_rows = np.flatnonzero(phase).astype(int)
        wire33_before = wire33(before_words)
        wire33_after = wire33(after_words)
        p2_signature_after_upstream = np.all(
            before_added[:, 24:30] == np.asarray(P2_FLAG_BITS, dtype=np.uint8), axis=1
        )

        changed_prior_rows = [
            row_diff(before_words, before_added, after_words, after_added, int(row))
            for row in np.flatnonzero(prior_changed)
        ]
        unexpected_rows = [
            row_diff(before_words, before_added, after_words, after_added, int(row))
            for row in np.flatnonzero(~row_matches)
        ]
        dense_rows = [
            int(row)
            for row in np.flatnonzero(prior_mask & np.all(before_words == 4095, axis=1))
        ]

        output["scenarios"][name] = {
            "preceding_target_rows": int(prior_mask.sum()),
            "preceding_kmb_matches_its_registered_prefix_map": bool(np.all(upstream_matches)),
            "p2_signature_rows_after_preceding_kmb": int(np.count_nonzero(p2_signature_after_upstream)),
            "p2_signature_still_matches_target_mask": bool(
                np.array_equal(p2_signature_after_upstream, p2_target)
            ),
            "p2_target_rows_match_exp406_code": p2_match,
            "preceding_target_outputs_preserved": prior_preserved,
            "other_off_branch_rows_identity": other_identity,
            "all_rows_match_composed_expectation": bool(np.all(row_matches)),
            "preceding_target_rows_changed_by_p2": int(np.count_nonzero(prior_changed)),
            "unexpected_rows": int(np.count_nonzero(~row_matches)),
            "changed_preceding_rows": changed_prior_rows,
            "first_unexpected_rows": unexpected_rows[:12],
            "wire33": {
                "preceding_targets_nonzero_before_p2": int(np.count_nonzero(wire33_before[prior_mask])),
                "preceding_targets_nonzero_after_p2": int(np.count_nonzero(wire33_after[prior_mask])),
                "preceding_target_rows_with_wire33_cleared": int(
                    np.count_nonzero(prior_mask & (wire33_before == 1) & (wire33_after == 0))
                ),
                "p0_dense_all_4095_rows": dense_rows,
            },
            "phase": {
                "upstream_flipped_rows": int(np.count_nonzero(before_phase)),
                "total_flipped_rows": int(len(phase_rows)),
                "preceding_target_flipped_rows": int(np.count_nonzero(phase[prior_mask])),
                "p2_target_flipped_rows": int(np.count_nonzero(phase[p2_target])),
                "other_off_branch_flipped_rows": int(np.count_nonzero(phase[other_off_branch])),
                "flipped_row_indices": phase_rows[:32].tolist(),
            },
            "resources": {
                "peak_qubits": int(combined.num_qubits),
                "upstream_dynamic_paid_toffolis": upstream_dynamic,
                "combined_dynamic_paid_toffolis": dynamic_total,
                "combined_dynamic_paid_toffolis_mean_per_row": dynamic_total / n_rows,
            },
        }

    passes = all(
        scenario["preceding_kmb_matches_its_registered_prefix_map"]
        and scenario["p2_target_rows_match_exp406_code"]
        and scenario["p2_signature_still_matches_target_mask"]
        and scenario["preceding_target_outputs_preserved"]
        and scenario["other_off_branch_rows_identity"]
        and scenario["all_rows_match_composed_expectation"]
        and scenario["phase"]["total_flipped_rows"] == 0
        and scenario["phase"]["upstream_flipped_rows"] == 0
        and scenario["resources"]["peak_qubits"] == 78
        for scenario in output["scenarios"].values()
    )
    output["status"] = "PASS_P2_CROSS_OUTPUT_IDENTITY_Q78" if passes else "FAIL_P2_CROSS_OUTPUT_IDENTITY"
    output["conclusion"] = (
        "The p2 KMB preserves every prior decoded output on the checked corpus."
        if passes else
        "At least one prior decoded output is changed or phase-flipped by the p2 KMB; the islands do not compose in this order under the frozen gate."
    )
    (OUT / "result.json").write_text(json.dumps(output, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(output, indent=2))


if __name__ == "__main__":
    main()
