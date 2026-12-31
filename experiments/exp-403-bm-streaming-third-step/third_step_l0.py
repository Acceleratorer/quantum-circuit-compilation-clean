"""Measure the S2 BM update on the old-L=0 branch of Exp-399."""
from __future__ import annotations

import hashlib
import importlib.util
import json
import sys
from pathlib import Path

import numpy as np


ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parent
EXP399_PATH = ROOT / "experiments/exp-399-bm-streaming-second-step/second_step.py"
KMB = OUT / "third_step_l0.kmb"
RECEIPT = OUT / "result.json"

spec = importlib.util.spec_from_file_location("exp399_streaming_second_step", EXP399_PATH)
assert spec and spec.loader
exp399 = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = exp399
spec.loader.exec_module(exp399)
km = exp399.km
bm = exp399.bm
FIELD = exp399.FIELD


def build_branch_stage():
    builder = km.CircuitBuilder()
    prefix = [builder.alloc_qubits(12) for _ in range(4)]
    added = builder.alloc_qubits(30)
    backup1 = added[:12]
    last = added[12:24]
    linear = added[24:27]
    shift = added[27:30]

    # l0=[L==0], then split it by whether the S2 discrepancy is zero.
    builder.x(linear[0])
    builder.x(linear[1])
    builder.ccx(linear[0], linear[1], linear[2])
    builder.x(linear[1])
    builder.x(linear[0])
    exp399.exp398.zero_xor(builder, prefix[2], backup1[10], backup1[:10])
    builder.x(backup1[10])  # nonzero S2 discrepancy
    builder.ccx(linear[2], backup1[10], shift[2])  # update=[L==0, S2!=0]
    builder.x(backup1[10])
    builder.ccx(linear[2], backup1[10], backup1[11])  # zero case=[L==0, S2==0]

    # Drop the temporary predicates before changing L. The update and zero
    # branch bits above now carry the decisions until their output coding.
    builder.x(linear[0])
    builder.x(linear[1])
    builder.ccx(linear[0], linear[1], linear[2])
    builder.x(linear[1])
    builder.x(linear[0])
    exp399.exp398.zero_xor(builder, prefix[2], backup1[10], backup1[:10])

    # In the L=0 branch, old last=1 and d2=S2. A nonzero d2 becomes C3
    # (already in prefix[2]) and replaces last discrepancy with S2.
    builder.cx(shift[2], last[0])
    for source, target in zip(prefix[2], last):
        builder.ccx(shift[2], source, target)

    # L=0,d2!=0 -> L=3,shift=1. L=0,d2=0 -> L=0,shift=4.
    builder.cx(shift[2], linear[0])
    builder.cx(shift[2], linear[1])
    builder.cx(shift[2], shift[1])
    builder.cx(backup1[11], shift[0])
    builder.cx(backup1[11], shift[1])
    builder.cx(backup1[11], shift[2])

    # shift[2] now equals the zero-case flag on the reachable inputs; using
    # L=3 distinguishes and clears the temporary nonzero-update flag.
    builder.ccx(linear[0], linear[1], shift[2])
    builder.cx(shift[2], backup1[11])

    return km.Circuit() + builder.finish_circuit(), prefix, added


def words_to_bits(words: np.ndarray) -> np.ndarray:
    return ((words[:, :, None] >> np.arange(12, dtype=np.uint16)) & 1).transpose(1, 2, 0).reshape(48, len(words)).astype(bool)


def bits_to_words(bits: np.ndarray) -> np.ndarray:
    grouped = bits.reshape(4, 12, bits.shape[1]).astype(np.uint16)
    return ((grouped * (np.uint16(1) << np.arange(12, dtype=np.uint16)[None, :, None])).sum(axis=1)).T


def field_bits(value: int) -> np.ndarray:
    return ((np.uint16(value) >> np.arange(12, dtype=np.uint16)) & 1).astype(bool)


def main() -> None:
    # Compose the exact Exp-399 two-symbol stream stage with this branch stage.
    base_kmb = OUT / "exp399_base.kmb"
    exp399.KMB = base_kmb
    base, prefix, added, _ = exp399.build()
    branch_stage, _, _ = build_branch_stage()
    circuit = base + branch_stage
    circuit.to_file(str(KMB), format="kmb")
    base_kmb.unlink(missing_ok=True)

    exp399_values, _ = exp399.inputs_for_check()
    l0_s2_values = np.asarray(
        [(0, 0, s2, (s2 * 37 + 19) & 0xFFF) for s2 in range(FIELD.order)],
        dtype=np.uint16,
    )
    values = np.vstack((exp399_values, l0_s2_values))
    expected_prefix = np.empty_like(values)
    expected_added = np.zeros((30, len(values)), dtype=bool)
    targeted_branch_cases = 0
    identity_cases = 0

    for row, symbols in enumerate(values):
        two_state = bm.bm_prefix_states((int(symbols[0]), int(symbols[1])), FIELD)[-1]
        if two_state.linear_complexity == 0:
            state = bm.bm_prefix_states(
                (int(symbols[0]), int(symbols[1]), int(symbols[2])), FIELD
            )[-1]
            targeted_branch_cases += 1
            coefficients = state.c_coefficients
            backup = state.backup_coefficients
            expected_prefix[row] = (
                coefficients[0] if len(coefficients) > 0 else 0,
                coefficients[1] if len(coefficients) > 1 else 0,
                coefficients[2] if len(coefficients) > 2 else 0,
                int(symbols[3]),
            )
        else:
            identity_cases += 1
            state = two_state
            coefficients = state.c_coefficients
            backup = state.backup_coefficients
            expected_prefix[row] = (
                coefficients[0] if len(coefficients) > 0 else 0,
                coefficients[1] if len(coefficients) > 1 else 0,
                int(symbols[2]),
                int(symbols[3]),
            )
        expected_added[:12, row] = field_bits(backup[0] if len(backup) > 0 else 0)
        expected_added[12:24, row] = field_bits(state.last_discrepancy)
        expected_added[24:27, row] = [(state.linear_complexity >> bit) & 1 for bit in range(3)]
        expected_added[27:30, row] = [(state.shift >> bit) & 1 for bit in range(3)]

    simulator = km.Simulator(batch_size=len(values), seed=4032026,
                             debug_print=False, counting_operations=True)
    simulator.use_same_registers_as(circuit)
    prefix_wires = km.array([q for word in prefix for q in word])
    added_wires = km.array(list(added))
    simulator.write_across_shots(prefix_wires, words_to_bits(values))
    simulator.do(circuit)
    actual_prefix = bits_to_words(simulator.read_across_shots(prefix_wires))
    actual_added = simulator.read_across_shots(added_wires)
    prefix_matches = np.array_equal(actual_prefix, expected_prefix)
    state_matches = np.array_equal(actual_added, expected_added)
    backup_clean = not np.any(actual_added[:12])
    phase_flips = int(np.count_nonzero(simulator.read_phase_flipped_across_shots()))
    assert prefix_matches and state_matches and backup_clean and phase_flips == 0

    with KMB.open("rb") as source:
        digest = hashlib.file_digest(source, "sha256").hexdigest()
    receipt = {
        "experiment": "exp-403-bm-streaming-third-step-l0-branch",
        "status": "PASS_S2_BM_UPDATE_ON_OLD_L0_BRANCH_ONLY",
        "scope": "Composes Exp-399 with a complete S2 BM update when the two-symbol state has L=0; the circuit is identity on the L=1 and L=2 branches. S3 remains pending.",
        "branch_map": {
            "L0_and_S2_zero": "C3=0, L=0, shift=4, last=1",
            "L0_and_S2_nonzero": "C3=S2, L=3, shift=1, last=S2",
            "other_L_branches": "identity; the two-symbol state and pending S2:S3 are preserved",
        },
        "resources": {
            "prefix_bits": 48,
            "added_qubits": 30,
            "peak_qubits": int(circuit.num_qubits),
            "peak_workspace_for_exp399_division": 22,
            "static_paid_toffolis": int(circuit.operation_statistics().num_toffoli_like),
            "kmb": KMB.name,
            "sha256": digest,
        },
        "coverage": {
            "exp399_structured_cases": len(exp399_values),
            "L0_branch_S2_values_exhaustive": FIELD.order,
            "targeted_L0_branch_cases": targeted_branch_cases,
            "other_L_state_identity_cases": identity_cases,
            "simulated_prefixes": len(values),
        },
        "verification": {
            "matches_model_or_scoped_identity": prefix_matches and state_matches,
            "S3_pending_word_preserved": bool(np.array_equal(actual_prefix[:, 3], values[:, 3])),
            "B1_clean": backup_clean,
            "phase_flips": phase_flips,
        },
        "limitation": "The L=1 and L=2 S2 update branches are not implemented. Those branches need a nonzero-denominator ratio and coefficient/last-discrepancy routing while preserving the pending S3 word. No all-branch S2 state map is claimed.",
    }
    RECEIPT.write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(receipt, indent=2))


if __name__ == "__main__":
    main()
