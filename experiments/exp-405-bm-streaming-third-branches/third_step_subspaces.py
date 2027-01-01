"""Measure the S2 BM update on old-L=1 and old-L=2 subspaces separately."""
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
spec = importlib.util.spec_from_file_location("exp399_streaming_exp405", EXP399_PATH)
assert spec and spec.loader
exp399 = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = exp399
spec.loader.exec_module(exp399)
km = exp399.km
ar = exp399.ar
bm = exp399.bm
FIELD = exp399.FIELD

PREFIX_WORDS = 4
ADDED_QUBITS = 30


def xor_word(builder, source, target) -> None:
    for src, dst in zip(source, target):
        builder.cx(src, dst)


def controlled_word_xor(builder, control, source, target) -> None:
    for src, dst in zip(source, target):
        builder.ccx(control, src, dst)


def multiply_in_place(builder, value, factor, workspace) -> int:
    """Map (value,factor) to (value*factor,factor) using borrowed scratch."""
    work = exp399.exp398.BorrowedScratchBuilder(builder, workspace)
    product = work.alloc_qubits(12)
    ar.mul_xor(work, value, factor, product)
    builder.swap(value, product)
    transcript = exp399.exp398.lw.inverse_stream_forward(work, factor)
    ar.mul_xor(work, value, factor, product)
    work.free(product)
    ar.inverse_inplace_reverse(work, factor, transcript)
    work.assert_released()
    return work.peak_in_use


def build_l1_stage():
    builder = km.CircuitBuilder()
    prefix = [builder.alloc_qubits(12) for _ in range(PREFIX_WORDS)]
    added = builder.alloc_qubits(ADDED_QUBITS)
    backup1 = added[:12]
    last = added[12:24]
    linear = added[24:27]
    shift = added[27:30]

    # L=1 has C1=last!=0, C2=0. d2=S2+C1^2*last.
    ar.linear_xor(builder, prefix[0], backup1, ar.square_columns(12))
    product_workspace = exp399.exp398.BorrowedScratchBuilder(builder, prefix[1][:1])
    ar.mul_xor(product_workspace, backup1, last, prefix[2])
    product_workspace.assert_released()
    ar.linear_xor(builder, prefix[0], backup1, ar.square_columns(12))
    workspace = km.array(list(backup1) + list(prefix[1]))
    peak_workspace = exp399.exp398.divide_in_place(builder, prefix[2], last, workspace)

    # A zero ratio means no discrepancy update: keep last unchanged, move
    # ratio into C2, preserve L=1, and advance shift from 2 to 3. For a
    # nonzero ratio, set B1=C1, update last to d2, and raise L to 2.
    # The safe factor lets the in-place multiply act as identity at r=0.
    exp399.exp398.zero_xor(builder, prefix[2], linear[2], backup1[:10])
    builder.cx(linear[2], prefix[2][0])
    peak_multiply_workspace = multiply_in_place(
        builder, last, prefix[2], km.array(list(backup1) + list(prefix[1]) + [shift[2]])
    )
    builder.cx(linear[2], prefix[2][0])

    builder.x(linear[2])  # [ratio != 0]
    builder.cx(linear[2], linear[0])
    builder.cx(linear[2], linear[1])
    builder.x(shift[0])
    builder.cx(linear[2], shift[1])
    builder.x(linear[2])
    exp399.exp398.zero_xor(builder, prefix[2], linear[2], backup1[:10])
    controlled_word_xor(builder, linear[1], prefix[0], backup1)
    xor_word(builder, prefix[2], prefix[1])
    xor_word(builder, prefix[1], prefix[2])
    return km.Circuit() + builder.finish_circuit(), prefix, added, max(peak_workspace, peak_multiply_workspace)


def build_l2_stage():
    builder = km.CircuitBuilder()
    prefix = [builder.alloc_qubits(12) for _ in range(PREFIX_WORDS)]
    added = builder.alloc_qubits(ADDED_QUBITS)
    backup1 = added[:12]
    last = added[12:24]
    linear = added[24:27]
    shift = added[27:30]

    # L=2 has C1=0, C2=last!=0, so d2=S2.
    workspace = km.array(list(backup1) + list(prefix[0]))
    peak_workspace = exp399.exp398.divide_in_place(builder, prefix[2], last, workspace)
    # For old L=2, S2's normalized discrepancy is the new C1 coefficient.
    # The previous last discrepancy and backup polynomial stay unchanged.
    # C1 starts at zero on this subspace, so these two word XORs move the
    # ratio into C1 and clear the consumed S2 word.
    xor_word(builder, prefix[2], prefix[0])
    xor_word(builder, prefix[0], prefix[2])
    builder.cx(linear[1], shift[0])
    builder.cx(linear[1], shift[1])
    return km.Circuit() + builder.finish_circuit(), prefix, added, peak_workspace


def field_bits(value: int) -> np.ndarray:
    return ((np.uint16(value) >> np.arange(12, dtype=np.uint16)) & 1).astype(bool)


def words_to_bits(words: np.ndarray) -> np.ndarray:
    return ((words[:, :, None] >> np.arange(12, dtype=np.uint16)) & 1).transpose(1, 2, 0).reshape(48, len(words)).astype(bool)


def bits_to_words(bits: np.ndarray) -> np.ndarray:
    grouped = bits.reshape(PREFIX_WORDS, 12, bits.shape[1]).astype(np.uint16)
    return ((grouped * (np.uint16(1) << np.arange(12, dtype=np.uint16)[None, :, None])).sum(axis=1)).T


def l1_inputs() -> tuple[np.ndarray, dict[str, int]]:
    rows: list[tuple[int, int, int, int]] = []
    # Every nonzero last discrepancy with zero and nonzero S2 ratios, over two
    # distinct first-ratio values; plus every ratio for unit last discrepancy.
    for a in range(1, FIELD.order):
        for first_ratio in (0, 1):
            c1 = a ^ first_ratio
            s1 = FIELD.mul(first_ratio, a) ^ FIELD.mul(a, a)
            for ratio in (0, 1):
                s2 = FIELD.mul(ratio, a) ^ FIELD.mul(FIELD.mul(c1, c1), a)
                rows.append((a, s1, s2, (a * 71 + ratio * 19 + first_ratio) & 0xFFF))
    a = 1
    for first_ratio in (0, 1, 0xFFF):
        c1 = a ^ first_ratio
        s1 = FIELD.mul(first_ratio, a) ^ FIELD.mul(a, a)
        for ratio in range(FIELD.order):
            s2 = FIELD.mul(ratio, a) ^ FIELD.mul(FIELD.mul(c1, c1), a)
            rows.append((a, s1, s2, (ratio * 97 + first_ratio) & 0xFFF))
    return np.asarray(rows, dtype=np.uint16), {
        "all_nonzero_last_values_with_ratios_0_and_1": FIELD.order - 1,
        "unit_last_all_ratios_for_first_ratios_0_1_4095": 3 * FIELD.order,
        "simulated_prefixes": len(rows),
    }


def l2_inputs() -> tuple[np.ndarray, dict[str, int]]:
    rows: list[tuple[int, int, int, int]] = []
    for last in range(1, FIELD.order):
        for ratio in (0, 1):
            rows.append((0, last, FIELD.mul(ratio, last), (last * 73 + ratio * 23) & 0xFFF))
    for ratio in range(FIELD.order):
        rows.append((0, 1, ratio, (ratio * 101 + 29) & 0xFFF))
    return np.asarray(rows, dtype=np.uint16), {
        "all_nonzero_last_values_with_ratios_0_and_1": FIELD.order - 1,
        "unit_last_all_ratios": FIELD.order,
        "simulated_prefixes": len(rows),
    }


def verify_branch(name: str, stage_builder, values: np.ndarray, metadata: dict[str, int]) -> dict:
    base_kmb = OUT / f"{name}_exp399_base.kmb"
    exp399.KMB = base_kmb
    base, prefix, added, _ = exp399.build()
    base_kmb.unlink(missing_ok=True)
    stage, _, _, peak_workspace = stage_builder()
    circuit = base + stage
    kmb = OUT / f"{name}_subspace.kmb"
    circuit.to_file(str(kmb), format="kmb")

    expected_prefix = np.empty_like(values)
    expected_added = np.zeros((ADDED_QUBITS, len(values)), dtype=bool)
    for row, symbols in enumerate(values):
        two = bm.bm_prefix_states((int(symbols[0]), int(symbols[1])), FIELD)[-1]
        expected_old_l = 1 if name == "l1" else 2
        assert two.linear_complexity == expected_old_l
        state = bm.bm_prefix_states(
            (int(symbols[0]), int(symbols[1]), int(symbols[2])), FIELD
        )[-1]
        coefficients = state.c_coefficients
        backup = state.backup_coefficients
        expected_prefix[row] = (
            coefficients[0] if len(coefficients) > 0 else 0,
            coefficients[1] if len(coefficients) > 1 else 0,
            coefficients[2] if len(coefficients) > 2 else 0,
            int(symbols[3]),
        )
        expected_added[:12, row] = field_bits(backup[0] if len(backup) > 0 else 0)
        expected_added[12:24, row] = field_bits(state.last_discrepancy)
        expected_added[24:27, row] = [(state.linear_complexity >> bit) & 1 for bit in range(3)]
        expected_added[27:30, row] = [(state.shift >> bit) & 1 for bit in range(3)]

    simulator = km.Simulator(batch_size=len(values), seed=4042026,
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
    b1_matches_model = np.array_equal(actual_added[:12], expected_added[:12])
    phase_flips = int(np.count_nonzero(simulator.read_phase_flipped_across_shots()))
    print(name, {"prefix_matches": prefix_matches, "state_matches": state_matches,
                "B1_matches_model": b1_matches_model, "phase_flips": phase_flips})
    if not prefix_matches or not state_matches:
        mismatch = np.argwhere(actual_prefix != expected_prefix)
        if len(mismatch):
            shot = int(mismatch[0, 0])
            print({"input": values[shot].tolist(), "actual_prefix": actual_prefix[shot].tolist(),
                   "expected_prefix": expected_prefix[shot].tolist()})
        mismatch = np.argwhere(actual_added != expected_added)
        if len(mismatch):
            shot = int(mismatch[0, 1])
            def word_at(bits, start):
                return sum(int(bits[start + bit, shot]) << bit for bit in range(12))
            print({"input": values[shot].tolist(),
                   "actual_added_words": [word_at(actual_added, offset) for offset in (0, 12)],
                   "expected_added_words": [word_at(expected_added, offset) for offset in (0, 12)],
                   "actual_L": sum(int(actual_added[24 + bit, shot]) << bit for bit in range(3)),
                   "expected_L": sum(int(expected_added[24 + bit, shot]) << bit for bit in range(3)),
                   "actual_shift": sum(int(actual_added[27 + bit, shot]) << bit for bit in range(3)),
                   "expected_shift": sum(int(expected_added[27 + bit, shot]) << bit for bit in range(3))})
    assert prefix_matches and state_matches and b1_matches_model and phase_flips == 0

    with kmb.open("rb") as source:
        digest = hashlib.file_digest(source, "sha256").hexdigest()
    return {
        "scope": f"Complete S2 BM update on the old-L={1 if name == 'l1' else 2} subspace only; S3 remains pending.",
        "resources": {
            "prefix_bits": 48,
            "added_qubits": ADDED_QUBITS,
            "peak_qubits": int(circuit.num_qubits),
            "peak_borrowed_workspace": peak_workspace,
            "static_paid_toffolis": int(circuit.operation_statistics().num_toffoli_like),
            "kmb": kmb.name,
            "sha256": digest,
        },
        "coverage": metadata,
        "verification": {
            "every_case_enters_requested_old_L_subspace": True,
            "matches_bm_state_model_after_S2": prefix_matches and state_matches,
            "S3_pending_word_preserved": bool(np.array_equal(actual_prefix[:, 3], values[:, 3])),
            "B1_matches_model": b1_matches_model,
            "borrowed_scratch_released": True,
            "phase_flips": phase_flips,
        },
    }


def main() -> None:
    l1_values, l1_coverage = l1_inputs()
    l2_values, l2_coverage = l2_inputs()
    l1_result = verify_branch("l1", build_l1_stage, l1_values, l1_coverage)
    l2_result = verify_branch("l2", build_l2_stage, l2_values, l2_coverage)
    receipt = {
        "experiment": "exp-405-bm-streaming-third-branches",
        "status": "PASS_S2_BM_UPDATES_ON_L1_AND_L2_SUBSPACES_SEPARATELY",
        "limitation": "These are separate subspace circuits, not one selector-controlled S2 update valid for all old-L branches. L=0 is covered by Exp-403. A universal branch selector and shared cleanup schedule are not implemented; no width impossibility is claimed.",
        "branches": {"L1": l1_result, "L2": l2_result},
    }
    (OUT / "result.json").write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(receipt, indent=2))


if __name__ == "__main__":
    main()
