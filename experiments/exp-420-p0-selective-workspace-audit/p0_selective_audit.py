"""Audit a branch-selective p=0 pivot decoder within the Q78 BM register."""
from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parent
RECEIPT = OUT / "result.json"
P0_PATH = ROOT / "experiments/exp-410-p0-bm-state-to-pivot-stage/p0_stage.py"


def load_module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


exp410 = load_module("exp420_exp410", P0_PATH)
exp407 = exp410.exp407
exp406 = exp410.exp406
km = exp410.km


def simulate(circuit, words, added, input_words, input_added, seed):
    simulator = km.Simulator(
        batch_size=len(input_words),
        seed=seed,
        debug_print=False,
        counting_operations=True,
    )
    simulator.use_same_registers_as(circuit)
    word_wires = km.array([qubit for word in words for qubit in word])
    simulator.write_across_shots(
        word_wires, exp407.words_to_bits(input_words)
    )
    simulator.write_across_shots(
        km.array(list(added)), input_added.T.astype(bool)
    )
    simulator.do(circuit)
    actual_words = exp407.bits_to_words(
        simulator.read_across_shots(word_wires)
    )
    actual_added = np.asarray(
        simulator.read_across_shots(added), dtype=np.uint8
    ).T
    phase = np.asarray(
        simulator.read_phase_flipped_across_shots(), dtype=bool
    )
    return actual_words, actual_added, phase


def main() -> None:
    prefixes, gf4_count, gf12_count = exp410.checked_prefixes()
    states = [
        exp410.bm.bm_prefix_states(prefix, exp410.FIELD)[-1].key()
        for prefix in prefixes
    ]
    prefix_array = np.asarray(prefixes, dtype=np.uint16)
    count = len(states)

    input_words = np.empty((count, 4), dtype=np.uint16)
    input_added = np.empty((count, exp410.ADDED_QUBITS), dtype=np.uint8)
    expected_stage_words = np.empty_like(input_words)
    expected_stage_added = np.empty_like(input_added)
    p0_mask = np.asarray(
        [(state[2], state[3]) == (1, 4) for state in states],
        dtype=bool,
    )

    for index, state in enumerate(states):
        packed_words, packed_added = exp410.state_register(state)
        input_words[index] = packed_words
        input_added[index] = packed_added
        expected_stage_words[index] = packed_words
        expected_stage_added[index] = packed_added
        if p0_mask[index]:
            code, flags = exp406.pivot_code_from_state(state, exp410.FIELD)
            expected_stage_words[index] = code
            expected_stage_added[index] = 0
            expected_stage_added[index, 24:27] = flags

    stage, stage_words, stage_added = exp410.build_stage()
    stage_words_out, stage_added_out, stage_phase = simulate(
        stage,
        stage_words,
        stage_added,
        input_words,
        input_added,
        4202026,
    )
    stage_matches = bool(
        np.array_equal(stage_words_out, expected_stage_words)
        and np.array_equal(stage_added_out, expected_stage_added)
    )
    assert stage_matches and not np.any(stage_phase)

    stage_word_bits = exp407.words_to_bits(stage_words_out).T.astype(np.uint8)
    stage_state_bits = np.concatenate(
        [stage_word_bits, stage_added_out], axis=1
    )
    global_clean = np.all(stage_state_bits == 0, axis=0)
    p0_clean = np.all(stage_state_bits[p0_mask] == 0, axis=0)
    global_clean_indices = np.flatnonzero(global_clean).astype(int).tolist()
    p0_clean_indices = np.flatnonzero(p0_clean).astype(int).tolist()
    p0_signature = np.all(stage_added_out[:, 24:30] == 0, axis=1)
    selector_unique = bool(np.array_equal(p0_signature, p0_mask))

    decoder, decoder_words, decoder_added, peak_forward, peak_reverse = (
        exp406.build_decoder()
    )
    full = stage + decoder
    actual_words, actual_added, phase = simulate(
        full,
        decoder_words,
        decoder_added,
        input_words,
        input_added,
        4202027,
    )

    expected_full_words = input_words.copy()
    expected_full_added = input_added.copy()
    expected_full_words[p0_mask] = prefix_array[p0_mask]
    expected_full_added[p0_mask] = 0
    row_matches = np.all(actual_words == expected_full_words, axis=1)
    row_matches &= np.all(actual_added == expected_full_added, axis=1)
    off_branch = ~p0_mask
    off_identity_rows = np.all(
        actual_words[off_branch] == input_words[off_branch], axis=1
    )
    off_identity_rows &= np.all(
        actual_added[off_branch] == input_added[off_branch], axis=1
    )
    target_matches = np.all(
        actual_words[p0_mask] == prefix_array[p0_mask], axis=1
    )
    target_added_clean = not bool(np.any(actual_added[p0_mask]))
    phase_flips = int(np.count_nonzero(phase))
    minimum_workspace = 27  # Exp-411's first passing 12-bit wrapper size.
    clean_after_selector = max(0, len(global_clean_indices) - 1)

    result = {
        "experiment": "exp-420-p0-selective-workspace-audit",
        "status": "AUDIT_BLOCKED_DIRECT_SELECTIVE_EXP406_HMR_WORKSPACE",
        "scope": (
            "Measure p=0 target behavior through Exp-410 plus Exp-406, "
            "off-branch identity, and globally clean workspace for the "
            "measured Exp-411 controlled inverse wrapper."
        ),
        "coverage": {
            "GF4_exhaustive_embedded_prefixes": gf4_count,
            "GF2_12_prefixes": gf12_count,
            "checked_BM_states": count,
            "p0_targets": int(np.count_nonzero(p0_mask)),
            "off_branch_states": int(np.count_nonzero(off_branch)),
        },
        "selector": {
            "post_stage_signature": "added[24:30] == 000000",
            "unique_on_checked_corpus": selector_unique,
        },
        "stage": {
            "matches_exp410_target_and_identity_model": stage_matches,
            "phase_flips": int(np.count_nonzero(stage_phase)),
        },
        "target_only_full_decoder": {
            "p0_prefixes_match": bool(np.all(target_matches)),
            "all_target_added_wires_clean": target_added_clean,
            "target_mismatch_count": int(np.count_nonzero(~target_matches)),
            "target_phase_flips": int(np.count_nonzero(phase[p0_mask])),
        },
        "unconditional_full_decoder_off_branch": {
            "exact_identity_states": int(np.count_nonzero(off_identity_rows)),
            "expected_identity_states": int(np.count_nonzero(off_branch)),
            "mismatched_states": int(
                np.count_nonzero(~off_identity_rows)
            ),
            "off_branch_phase_flips": int(np.count_nonzero(phase[off_branch])),
        },
        "workspace": {
            "register_qubits": int(full.num_qubits),
            "minimum_measured_clean_wires": minimum_workspace,
            "wires_zero_on_all_post_stage_states": len(global_clean_indices),
            "global_clean_wire_indices": global_clean_indices,
            "wires_zero_on_all_p0_targets": len(p0_clean_indices),
            "p0_clean_wire_indices": p0_clean_indices,
            "globally_clean_after_selector_reservation": clean_after_selector,
            "shortfall_for_exp411_wrapper": max(
                0, minimum_workspace - clean_after_selector
            ),
        },
        "resources": {
            "peak_qubits": int(full.num_qubits),
            "static_paid_toffolis": int(
                full.operation_statistics().num_toffoli_like
            ),
            "exp406_peak_forward_workspace": int(peak_forward),
            "exp406_peak_reverse_workspace": int(peak_reverse),
        },
        "verification": {
            "all_p0_outputs_match": bool(np.all(target_matches)),
            "p0_added_wires_clean": target_added_clean,
            "selector_signature_is_unique": selector_unique,
            "off_branch_identity_after_unconditional_decoder": bool(
                np.all(off_identity_rows)
            ),
            "total_phase_flips": phase_flips,
        },
        "limitation": (
            "The target-only Exp-410 plus Exp-406 composition passes, but the "
            "unconditional decoder changes off-branch states. Directly "
            "controlling Exp-406 with the Exp-411 HMR wrapper is blocked by "
            "the measured clean-wire deficit. This does not rule out a "
            "specialized p=0 decoder or selector-aware HMR."
        ),
    }
    RECEIPT.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
