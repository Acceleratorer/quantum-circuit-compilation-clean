"""Compose the Exp-415 p3 and p4 branch-selective decoder stages."""
from __future__ import annotations

import hashlib
import importlib.util
import io
import json
import sys
from pathlib import Path

import numpy as np


ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parent
EXP415 = ROOT / "experiments/exp-415-selective-bm-decoder"
P412 = ROOT / "experiments/exp-412-p3-p4-flag-relocation/flag_relocation.py"
RECEIPT = OUT / "result.json"


def load_module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


exp412 = load_module("exp418_exp412", P412)
km = exp412.km
exp415 = load_module(
    "exp418_exp415", ROOT / "experiments/exp-415-selective-bm-decoder/selective_decoder.py"
)


def digest(circuit) -> str:
    blob = io.BytesIO()
    circuit.to_file(blob, format="kmb")
    return hashlib.sha256(blob.getvalue()).hexdigest()


def main() -> None:
    prefixes, states, input_words, input_added, gf4_count, gf12_count = exp412.bm_inputs()
    prefix_array = np.asarray(prefixes, dtype=np.uint16)
    p3_path = EXP415 / "p3_stage_adapter_selective_decoder.kmb"
    p4_path = EXP415 / "p4_stage_adapter_selective_decoder.kmb"
    p3 = km.Circuit.from_file(str(p3_path))
    p4 = km.Circuit.from_file(str(p4_path))

    # Both artifacts use the same 78-wire order: four 12-bit words then
    # thirty added wires. Their branch-local identity claims allow sequencing.
    composed = km.Circuit() + p3 + p4
    p3_mask = np.asarray([(state[2], state[3]) == (4, 1) for state in states], dtype=bool)
    p4_mask = np.asarray([(state[2], state[3]) == (0, 5) for state in states], dtype=bool)
    target_mask = p3_mask | p4_mask
    assert not np.any(p3_mask & p4_mask)

    # The p4 stage recreates added[26] on the already-decoded p3 states.
    # In this corpus, added[24:26] == 00 identifies just p3+p4 outputs; p4's
    # output has word[3] == 0. XOR the two matching predicates to clear only
    # the stale p3 marker while preserving both branch-local results.
    cleanup_builder = km.CircuitBuilder()
    cleanup_words = [cleanup_builder.alloc_qubits(12) for _ in range(4)]
    cleanup_added = cleanup_builder.alloc_qubits(30)
    exp415.mcx_pattern(
        cleanup_builder,
        [(cleanup_added[24], 0), (cleanup_added[25], 0)],
        cleanup_added[26],
        cleanup_added[0:3],
    )
    exp415.mcx_pattern(
        cleanup_builder,
        [(cleanup_added[24], 0), (cleanup_added[25], 0)]
        + [(qubit, 0) for qubit in cleanup_words[3]],
        cleanup_added[26],
        cleanup_added[0:12],
    )
    cleanup = cleanup_builder.finish_circuit()
    composed = composed + cleanup
    artifact = OUT / "p3_p4_composed_selective_decoder.kmb"
    composed.to_file(str(artifact), format="kmb")

    pre_cleanup_words, pre_cleanup_added, _, _ = exp412.simulate(
        km.Circuit() + p3 + p4,
        cleanup_words, cleanup_added, input_words, input_added, 4183026,
    )
    pre_cleanup_selector = (
        (pre_cleanup_added[:, 24] == 0) & (pre_cleanup_added[:, 25] == 0)
    )
    pre_cleanup_zero_word3 = pre_cleanup_words[:, 3] == 0
    selector_first = pre_cleanup_selector
    selector_second = pre_cleanup_selector & pre_cleanup_zero_word3
    assert np.array_equal(selector_first, target_mask)
    assert np.array_equal(selector_second, p4_mask)

    actual_words, actual_added, phase_mask, _ = exp412.simulate(
        composed,
        cleanup_words, cleanup_added, input_words, input_added, 4184026,
    )

    expected_words = input_words.copy()
    expected_words[target_mask] = prefix_array[target_mask]
    expected_added = input_added.copy()
    expected_added[target_mask] = 0

    words_match = bool(np.array_equal(actual_words, expected_words))
    added_match = bool(np.array_equal(actual_added, expected_added))
    target_phase_flips = int(np.count_nonzero(phase_mask[target_mask]))
    off_phase_flips = int(np.count_nonzero(phase_mask[~target_mask]))
    total_phase_flips = int(np.count_nonzero(phase_mask))
    assert words_match and added_match and total_phase_flips == 0
    assert int(composed.num_qubits) == 78

    branch_results = {}
    for name, mask in (("p3", p3_mask), ("p4", p4_mask)):
        branch_results[name] = {
            "target_states": int(np.count_nonzero(mask)),
            "target_prefix_matches": bool(np.array_equal(actual_words[mask], prefix_array[mask])),
            "target_added_wires_clean": bool(not np.any(actual_added[mask])),
            "phase_flips": int(np.count_nonzero(phase_mask[mask])),
            "other_selected_branch_states": int(np.count_nonzero(
                p4_mask if name == "p3" else p3_mask
            )),
        }

    result = {
        "experiment": "exp-418-p3-p4-composed-selective-decoder",
        "status": "PASS_P3_P4_COMPOSED_SELECTIVE_DECODER",
        "scope": "Sequential composition of the existing Exp-415 branch-selective p3 and p4 KMB artifacts.",
        "coverage": {
            "GF4_exhaustive_embedded_prefixes": gf4_count,
            "GF2_12_prefixes": gf12_count,
            "checked_BM_states": len(states),
            "decoded_target_states": int(np.count_nonzero(target_mask)),
            "off_branch_identity_states": int(np.count_nonzero(~target_mask)),
        },
        "branches": branch_results,
        "verification": {
            "target_prefixes_match": bool(np.array_equal(actual_words[target_mask], prefix_array[target_mask])),
            "target_added_wires_clean": bool(not np.any(actual_added[target_mask])),
            "off_branch_words_and_added_are_exact_identity": bool(
                np.array_equal(actual_words[~target_mask], input_words[~target_mask])
                and np.array_equal(actual_added[~target_mask], input_added[~target_mask])
            ),
            "added24_added25_zero_predicate_matches_p3_p4_union": bool(
                np.array_equal(selector_first, target_mask)
            ),
            "same_predicate_and_zero_word3_matches_p4": bool(
                np.array_equal(selector_second, p4_mask)
            ),
            "net_cleanup_toggle_matches_p3": bool(
                np.array_equal(selector_first ^ selector_second, p3_mask)
            ),
            "all_words_and_added_match_union_model": words_match and added_match,
            "total_phase_flips": total_phase_flips,
            "target_phase_flips": target_phase_flips,
            "off_branch_phase_flips": off_phase_flips,
        },
        "resources": {
            "peak_qubits": int(composed.num_qubits),
            "static_paid_toffolis": int(composed.operation_statistics().num_toffoli_like),
            "p3_standalone_toffolis": int(p3.operation_statistics().num_toffoli_like),
            "p4_standalone_toffolis": int(p4.operation_statistics().num_toffoli_like),
        },
        "artifact": {
            "file": artifact.name,
            "sha256": digest(composed),
        },
        "limitations": [
            "This composes only p3 and p4 branch tails; p0, p1, p2, S3, and a complete BM decoder remain open.",
            "Correctness is established on the 768-state basis corpus, not arbitrary 78-bit inputs or selector superpositions.",
        ],
    }
    RECEIPT.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
