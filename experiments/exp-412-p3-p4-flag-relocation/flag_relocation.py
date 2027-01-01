"""Move Exp-407/408 pivot flags into Exp-406's decoder input slots."""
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
RECEIPT = OUT / "result.json"
ADAPTER_KMB = OUT / "flag_relocation_adapter.kmb"
P3_PATH = ROOT / "experiments/exp-407-bm-state-to-pivot-stage/p3_stage.py"
P4_PATH = ROOT / "experiments/exp-408-p4-bm-state-to-pivot-stage/p4_stage.py"


def load_module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


exp407 = load_module("exp412_exp407", P3_PATH)
exp408 = load_module("exp412_exp408", P4_PATH)
km = exp407.km
FIELD = exp407.FIELD
exp406 = exp407.exp406
ADDED_QUBITS = exp407.ADDED_QUBITS


def c3x_dirty(builder, controls, target, dirty) -> None:
    """Three-control X with an arbitrary dirty wire restored exactly."""
    a, b, c = controls
    builder.ccx(a, b, dirty)
    builder.ccx(dirty, c, target)
    builder.ccx(a, b, dirty)
    builder.ccx(dirty, c, target)


def build_adapter():
    builder = km.CircuitBuilder()
    [builder.alloc_qubits(12) for _ in range(4)]
    added = builder.alloc_qubits(ADDED_QUBITS)
    source = added[24:27]
    target = added[27:30]
    dirty = added[0]

    # On p3/p4 stage outputs, source=111 and target=000. The staged copies
    # make target[0] a marker while source[2] remains set. On the other valid
    # BM states, source[2]=0 or the target-shift pattern blocks each step.
    c3x_dirty(builder, [source[0], source[1], source[2]], target[0], dirty)
    c3x_dirty(builder, [target[0], source[1], source[2]], source[0], dirty)
    c3x_dirty(builder, [target[0], source[1], source[2]], target[1], dirty)
    c3x_dirty(builder, [target[0], target[1], source[2]], source[1], dirty)
    c3x_dirty(builder, [target[0], target[1], source[2]], target[2], dirty)
    c3x_dirty(builder, [target[0], target[1], target[2]], source[2], dirty)

    return km.Circuit() + builder.finish_circuit()


def simulate(circuit, words, added, input_words, input_added, seed):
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
    phase_mask = np.asarray(
        simulator.read_phase_flipped_across_shots(), dtype=bool
    ).reshape(-1)
    return actual_words, actual_added, phase_mask, simulator


def bm_inputs():
    prefixes, gf4_count, gf12_count = exp407.checked_prefixes()
    states = [
        exp407.bm.bm_prefix_states(prefix, FIELD)[-1].key()
        for prefix in prefixes
    ]
    words = np.empty((len(states), 4), dtype=np.uint16)
    added = np.empty((len(states), ADDED_QUBITS), dtype=np.uint8)
    for index, state in enumerate(states):
        words[index], added[index] = exp407.state_register(state)
    return prefixes, states, words, added, gf4_count, gf12_count


def expected_relocated(states, input_words, input_added, selected_branch):
    expected_words = input_words.copy()
    expected_added = input_added.copy()
    target_count = 0
    for index, state in enumerate(states):
        signature = (state[2], state[3])
        selected = signature == selected_branch
        if not selected:
            continue
        code, flags = exp406.pivot_code_from_state(state, FIELD)
        expected_words[index] = code
        expected_added[index] = 0
        expected_added[index, 27:30] = flags
        target_count += 1
    return expected_words, expected_added, target_count


def first_mismatch(actual_words, actual_added, expected_words, expected_added):
    diff = np.argwhere(actual_words != expected_words)
    if len(diff):
        return {"shot": int(diff[0, 0]), "kind": "words", "index": int(diff[0, 1])}
    diff = np.argwhere(actual_added != expected_added)
    if len(diff):
        return {"shot": int(diff[0, 0]), "kind": "added", "index": int(diff[0, 1])}
    return None


def circuit_digest(circuit) -> str:
    blob = io.BytesIO()
    circuit.to_file(blob, format="kmb")
    return hashlib.sha256(blob.getvalue()).hexdigest()


def main() -> None:
    prefixes, states, input_words, input_added, gf4_count, gf12_count = bm_inputs()
    prefix_array = np.asarray(prefixes, dtype=np.uint16)
    adapter = build_adapter()
    stage_specs = (
        ("p3", (4, 1), exp407.build_stage),
        ("p4", (0, 5), exp408.build_stage),
    )
    branch_receipts = {}

    for name, signature, build_stage in stage_specs:
        stage, words, added = build_stage()
        composed = km.Circuit() + stage + adapter
        composed_name = f"{name}_stage_plus_adapter.kmb"
        composed.to_file(str(OUT / composed_name), format="kmb")
        expected_words, expected_added, selected_count = expected_relocated(
            states, input_words, input_added, signature
        )
        actual_words, actual_added, phase_mask, _ = simulate(
            composed, words, added, input_words, input_added, 4122026
        )
        mismatch = first_mismatch(
            actual_words, actual_added, expected_words, expected_added
        )
        phase_flips = int(np.count_nonzero(phase_mask))
        assert mismatch is None and phase_flips == 0
        assert int(composed.num_qubits) <= 78

        branch_receipts[name] = {
            "composition": f"Exp-{407 if name == 'p3' else 408} stage + flag adapter",
            "input_signature": {"L": signature[0], "shift": signature[1]},
            "selected_states": selected_count,
            "off_branch_identity_states": len(states) - selected_count,
            "all_words_and_added_bits_match_expected": True,
            "phase_flips": phase_flips,
            "peak_qubits": int(composed.num_qubits),
            "static_paid_toffolis": int(composed.operation_statistics().num_toffoli_like),
            "kmb": composed_name,
            "sha256": circuit_digest(composed),
        }

    decoder, _, _, peak_forward, peak_reverse = exp406.build_decoder()
    adapter.to_file(str(ADAPTER_KMB), format="kmb")
    decode_receipts = {}
    for name, signature, build_stage in stage_specs:
        stage, words, added = build_stage()
        composed = km.Circuit() + stage + adapter + decoder
        composed_name = f"{name}_stage_adapter_decoder.kmb"
        composed.to_file(str(OUT / composed_name), format="kmb")
        actual_words, actual_added, phase_mask, _ = simulate(
            composed, words, added, input_words, input_added, 4123026
        )
        target_mask = np.asarray(
            [(state[2], state[3]) == signature for state in states], dtype=bool
        )
        phase_flips = int(np.count_nonzero(phase_mask))
        target_matches = int(np.count_nonzero(
            np.all(actual_words[target_mask] == prefix_array[target_mask], axis=1)
            & np.all(actual_added[target_mask] == 0, axis=1)
        ))
        off_branch_matches = int(np.count_nonzero(
            np.all(actual_words[~target_mask] == input_words[~target_mask], axis=1)
            & np.all(actual_added[~target_mask] == input_added[~target_mask], axis=1)
        ))
        decode_receipts[name] = {
            "composition": f"Exp-{407 if name == 'p3' else 408} stage + flag adapter + Exp-406 decoder",
            "target_states": int(np.count_nonzero(target_mask)),
            "target_states_decoded_to_original_prefix_with_clean_added": target_matches,
            "off_branch_identity_states": int(np.count_nonzero(~target_mask)),
            "off_branch_identity_matches": off_branch_matches,
            "phase_flips": phase_flips,
            "target_phase_flips": int(np.count_nonzero(phase_mask[target_mask])),
            "off_branch_phase_flips": int(np.count_nonzero(phase_mask[~target_mask])),
            "peak_qubits": int(composed.num_qubits),
            "static_paid_toffolis": int(composed.operation_statistics().num_toffoli_like),
            "kmb": composed_name,
            "first_off_branch_mismatch": first_mismatch(
                actual_words[~target_mask], actual_added[~target_mask],
                input_words[~target_mask], input_added[~target_mask],
            ),
            "sha256": circuit_digest(composed),
        }

    result = {
        "experiment": "exp-412-p3-p4-flag-relocation",
        "status": "PASS_BRANCH_STAGES_ADAPTER; DECODER_COMPOSITION_HAS_OFF_BRANCH_SELECTOR_BLOCKER",
        "scope": (
            "Compose the Exp-407 p3 stage and Exp-408 p4 stage separately with a reversible "
            "adapter that moves intermediate flags from added[24:27] to Exp-406 decoder slots added[27:30]."
        ),
        "adapter": {
            "signature": "source flags L=7 in added[24:27], with intermediate shift=0 in added[27:30]",
            "operation": "six 3-control X gates move the three flags in sequence",
            "dirty_ancilla": "added[0] borrowed as dirty and restored by every 3-control decomposition",
            "extra_qubits_allocated": 0,
            "kmb": ADAPTER_KMB.name,
        },
        "coverage": {
            "GF4_exhaustive_embedded_prefixes": gf4_count,
            "GF2_12_prefixes": gf12_count,
            "checked_BM_states": len(states),
        },
        "decoder_workspace": {
            "streamed_inverse_forward_peak_borrowed_qubits": int(peak_forward),
            "streamed_inverse_reverse_peak_borrowed_qubits": int(peak_reverse),
        },
        "stage_plus_adapter": branch_receipts,
        "stage_adapter_decoder": decode_receipts,
        "decoder_blocker": (
            "The Exp-406 decoder is an all-domain pivot-code decoder. After a branch stage plus adapter, "
            "the other BM branches remain identity BM states, not pivot codes; running the decoder globally "
            "therefore violates the required off-branch identity. A branch-selective decoder wrapper is not "
            "implemented in this experiment."
        ),
        "limitations": [
            "Selector correctness is checked on the seven valid BM-state classes, not arbitrary 78-bit strings.",
            "The p3 and p4 stages are composed separately. Their naive sequential composition is not claimed.",
            "No complete BM-state decoder or encoder is claimed.",
        ],
    }
    RECEIPT.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
