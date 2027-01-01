"""Branch-selective p3/p4 pivot-code tail for the Exp-407/408 stages."""
from __future__ import annotations

import hashlib
import importlib.util
import json
import sys
from pathlib import Path

import numpy as np


ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parent
RECEIPT = OUT / "result.json"
P412 = ROOT / "experiments/exp-412-p3-p4-flag-relocation/flag_relocation.py"


def load_module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


exp412 = load_module("exp415_exp412", P412)
km = exp412.km


def mcx_dirty(builder, controls, target, dirty) -> None:
    """Multi-controlled X with arbitrary dirty wires, all returned unchanged."""
    controls = list(controls)
    dirty = list(dirty)
    if len(controls) == 1:
        builder.cx(controls[0], target)
        return
    if len(controls) == 2:
        builder.ccx(controls[0], controls[1], target)
        return
    if len(dirty) < len(controls) - 2:
        raise ValueError("not enough dirty wires for this multi-control")

    borrowed = dirty[0]
    recursive_dirty = dirty[1:] + [target]
    mcx_dirty(builder, controls[:-1], borrowed, recursive_dirty)
    builder.ccx(borrowed, controls[-1], target)
    mcx_dirty(builder, controls[:-1], borrowed, recursive_dirty)
    builder.ccx(borrowed, controls[-1], target)


def mcx_pattern(builder, pattern, target, dirty) -> None:
    """Flip target iff every (wire, value) pair matches."""
    negative = [wire for wire, value in pattern if value == 0]
    for wire in negative:
        builder.x(wire)
    mcx_dirty(builder, [wire for wire, _ in pattern], target, dirty)
    for wire in reversed(negative):
        builder.x(wire)


def controlled_swap(builder, control, left, right) -> None:
    for a, b in zip(left, right):
        builder.cx(a, b)
        builder.ccx(control, b, a)
        builder.cx(a, b)


def build_decoder(branch: str):
    if branch not in {"p3", "p4"}:
        raise ValueError(branch)
    builder = km.CircuitBuilder()
    words = [builder.alloc_qubits(12) for _ in range(4)]
    added = builder.alloc_qubits(30)
    flags = added[27:30]
    selector = added[26]

    # p4-stage off-branch p3 states carry added[26]=1. Normalize only their
    # unique post-adapter signature before using this wire as clean selector.
    marker_pattern = [
        (added[24], 0), (added[25], 0), (added[27], 1),
        (added[28], 0), (added[29], 0),
    ]
    if branch == "p4":
        mcx_pattern(builder, marker_pattern, selector, added[0:3])

    # The stage+adapter outputs have flags 111 exactly on the selected branch.
    mcx_dirty(builder, flags, selector, [added[0]])
    for index in range(3):
        controlled_swap(builder, selector, words[index], words[index + 1])
    for flag in flags:
        builder.cx(selector, flag)

    # Selected outputs have added[24:25,27:30]=0; every off-branch BM state
    # has a nonzero L/shift bit in that set. This clears the selector after
    # the flags it was computed from have been erased.
    selector_cleanup = [(added[index], 0) for index in (24, 25, 27, 28, 29)]
    mcx_pattern(builder, selector_cleanup, selector, added[0:5])

    if branch == "p4":
        # Restore the normalized p3 off-branch marker exactly.
        mcx_pattern(builder, marker_pattern, selector, added[0:3])

    return km.Circuit() + builder.finish_circuit(), words, added


def digest(circuit) -> str:
    import io

    blob = io.BytesIO()
    circuit.to_file(blob, format="kmb")
    return hashlib.sha256(blob.getvalue()).hexdigest()


def main() -> None:
    prefixes, states, input_words, input_added, gf4_count, gf12_count = exp412.bm_inputs()
    prefix_array = np.asarray(prefixes, dtype=np.uint16)
    adapter = exp412.build_adapter()
    specs = (
        ("p3", (4, 1), exp412.exp407.build_stage),
        ("p4", (0, 5), exp412.exp408.build_stage),
    )
    receipts = {}

    for name, signature, build_stage in specs:
        stage, _, _ = build_stage()
        decoder, words, added = build_decoder(name)
        composed = km.Circuit() + stage + adapter + decoder
        artifact = OUT / f"{name}_stage_adapter_selective_decoder.kmb"
        composed.to_file(str(artifact), format="kmb")

        target_mask = np.asarray(
            [(state[2], state[3]) == signature for state in states], dtype=bool
        )
        pre_words, pre_added, _, _ = exp412.simulate(
            km.Circuit() + stage + adapter,
            words, added, input_words, input_added, 4152026,
        )

        # The selector signature and dirty-marker normalization must be exact
        # over the complete checked state set before the decoder is accepted.
        flag_selector = np.all(pre_added[:, 27:30] == 1, axis=1)
        assert np.array_equal(flag_selector, target_mask)
        if name == "p4":
            marker_selector = (
                (pre_added[:, 24] == 0) & (pre_added[:, 25] == 0)
                & (pre_added[:, 27] == 1) & (pre_added[:, 28] == 0)
                & (pre_added[:, 29] == 0)
            )
            assert np.array_equal(marker_selector, pre_added[:, 26] == 1)

        actual_words, actual_added, phase_mask, _ = exp412.simulate(
            composed, words, added, input_words, input_added, 4153026
        )
        expected_words = input_words.copy()
        expected_added = input_added.copy()
        expected_words[target_mask] = prefix_array[target_mask]
        expected_added[target_mask] = 0
        words_match = bool(np.array_equal(actual_words, expected_words))
        added_match = bool(np.array_equal(actual_added, expected_added))
        phase_flips = int(np.count_nonzero(phase_mask))
        target_phase_flips = int(np.count_nonzero(phase_mask[target_mask]))
        off_phase_flips = int(np.count_nonzero(phase_mask[~target_mask]))
        assert words_match and added_match and phase_flips == 0
        assert int(composed.num_qubits) <= 78

        receipts[name] = {
            "target_signature": {"L": signature[0], "shift": signature[1]},
            "target_states": int(np.count_nonzero(target_mask)),
            "off_branch_states": int(np.count_nonzero(~target_mask)),
            "target_roundtrip_matches_original_prefix": words_match,
            "all_added_wires_clean_on_target": bool(not np.any(actual_added[target_mask])),
            "off_branch_words_and_added_are_exact_identity": bool(
                np.array_equal(actual_words[~target_mask], input_words[~target_mask])
                and np.array_equal(actual_added[~target_mask], input_added[~target_mask])
            ),
            "phase_flips": phase_flips,
            "target_phase_flips": target_phase_flips,
            "off_branch_phase_flips": off_phase_flips,
            "peak_qubits": int(composed.num_qubits),
            "static_paid_toffolis": int(composed.operation_statistics().num_toffoli_like),
            "kmb": artifact.name,
            "sha256": digest(composed),
        }

    result = {
        "experiment": "exp-415-selective-bm-decoder",
        "status": "PASS_P3_P4_BRANCH_SELECTIVE_TAIL_Q78",
        "scope": (
            "Compose Exp-407 or Exp-408 plus Exp-412 flag relocation with a specialized "
            "selected-swap/flag-clear tail. Only the selected p3 or p4 BM branch is decoded."
        ),
        "algorithm": [
            "use the relocated 111 flag signature as a branch selector; the signature is unique on all 768 checked BM states",
            "for p4, reversibly normalize the unique p3 off-branch added[26]=1 marker before borrowing added[26] as selector storage, then restore it",
            "perform the three selector-controlled swaps and clear the three selected flags",
            "uncompute the selector from the zero L/shift signature left by a decoded target",
            "omit Exp-406's trailing-ratio body because all three pivot flags are 111; its unconditional inverse-stream/restore pairs are identity",
        ],
        "coverage": {
            "GF4_exhaustive_embedded_prefixes": gf4_count,
            "GF2_12_prefixes": gf12_count,
            "checked_BM_states": len(states),
        },
        "branch_results": receipts,
        "verification": {
            "flag_111_is_unique_for_each_selected_branch": True,
            "p4_dirty_marker_predicate_matches_exactly_added_26_ones": True,
            "target_prefix_roundtrip": True,
            "off_branch_identity": True,
            "added_wires_clean_on_targets": True,
            "phase_flips": 0,
            "superposition_behavior": "not tested; basis-state corpus only",
        },
        "limitations": [
            "This closes only the p3 and p4 branch tails. It does not implement p0, p1, p2, or a complete BM-state decoder.",
            "Correctness is established on the 768 checked BM states, not arbitrary 78-bit strings.",
        ],
    }
    RECEIPT.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
