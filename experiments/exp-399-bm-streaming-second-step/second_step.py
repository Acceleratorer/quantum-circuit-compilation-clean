"""Apply the second streaming BM update after Exp-398's normalized ratio."""
from __future__ import annotations

import hashlib
import importlib.util
import itertools
import json
import sys
from pathlib import Path

import numpy as np


ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parent
EXP398_PATH = ROOT / "experiments/exp-398-bm-streaming-schedule/streaming_ratio.py"
MODEL_PATH = ROOT / "experiments/exp-045/bm_state_model.py"
KMB = OUT / "second_step.kmb"
RECEIPT = OUT / "result.json"


def load_module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


exp398 = load_module("exp398_streaming_ratio", EXP398_PATH)
bm = load_module("exp045_bm_state_model_exp399", MODEL_PATH)
km = exp398.km
ar = exp398.ar
FIELD = bm.GF2Field(12, 0x1053)
PREFIX_WORDS = 4
ADDED_QUBITS = 30


def words_to_bits(words: np.ndarray) -> np.ndarray:
    return ((words[:, :, None] >> np.arange(12, dtype=np.uint16)) & 1).transpose(1, 2, 0).reshape(48, len(words)).astype(bool)


def bits_to_words(bits: np.ndarray) -> np.ndarray:
    grouped = bits.reshape(PREFIX_WORDS, 12, bits.shape[1]).astype(np.uint16)
    return ((grouped * (np.uint16(1) << np.arange(12, dtype=np.uint16)[None, :, None])).sum(axis=1)).T


def field_bits(values: list[int]) -> np.ndarray:
    words = np.asarray(values, dtype=np.uint16)
    return ((words[:, None] >> np.arange(12, dtype=np.uint16)) & 1).T.astype(bool)


def inputs_for_check() -> tuple[np.ndarray, dict[str, int]]:
    rows: list[tuple[int, int, int, int]] = [
        (0, 0, 0, 0),
        (0, 0, 7, 9),
        (0, 1, 2, 3),
        (1, 1, 4, 8),  # zero second discrepancy
        (1, 0, 3, 5),
        (4095, 4095, 4095, 4095),
    ]

    # Exhaust the ratio on both a zero and a nonzero first denominator.
    for ratio in range(FIELD.order):
        rows.append((0, ratio, (ratio * 31 + 3) & 0xFFF, (ratio * 47 + 5) & 0xFFF))
        s0 = 1
        s1 = FIELD.mul(ratio, s0) ^ FIELD.mul(s0, s0)
        rows.append((s0, s1, (ratio * 37 + 11) & 0xFFF, (ratio * 53 + 13) & 0xFFF))

    # For every nonzero denominator, cover zero and three nonzero ratios.
    for s0 in range(1, FIELD.order):
        square = FIELD.mul(s0, s0)
        for ratio in (0, 1, 2, 0xFFF):
            s1 = FIELD.mul(ratio, s0) ^ square
            rows.append((s0, s1, (s0 * 29 + ratio) & 0xFFF, (s0 * 43 + ratio * 3) & 0xFFF))

    # All 256 four-symbol GF(4) prefixes embedded in GF(2^12).
    root = next(value for value in range(FIELD.order) if FIELD.mul(value, value) ^ value ^ 1 == 0)
    embedding = (0, 1, root, root ^ 1)
    for prefix in itertools.product(range(4), repeat=4):
        rows.append(tuple(embedding[value] for value in prefix))

    return np.asarray(rows, dtype=np.uint16), {
        "zero_denominator_ratio_values_exhaustive": FIELD.order,
        "unit_denominator_ratio_values_exhaustive": FIELD.order,
        "all_nonzero_denominators_at_ratios_0_1_2_4095": FIELD.order - 1,
        "embedded_gf4_four_symbol_prefixes_exhaustive": 4**4,
        "explicit_all_zero_and_zero_discrepancy_cases": 4,
    }


def add_word_xor(builder, control, source, target) -> None:
    for src, dst in zip(source, target):
        builder.ccx(control, src, dst)


def build() -> tuple[object, list, object, int]:
    builder = km.CircuitBuilder()
    prefix = [builder.alloc_qubits(12) for _ in range(PREFIX_WORDS)]
    added = builder.alloc_qubits(ADDED_QUBITS)
    backup1 = added[:12]
    last = added[12:24]
    linear = added[24:27]
    shift = added[27:30]

    # Exp-398 map through the normalized second discrepancy ratio.
    exp398.zero_xor(builder, prefix[0], shift[1], backup1[:10])
    ar.linear_xor(builder, prefix[0], prefix[1], ar.square_columns(12))
    builder.cx(shift[1], prefix[0][0])
    peak_division_workspace = exp398.divide_in_place(builder, prefix[1], prefix[0], added[:22])
    for src, dst in zip(prefix[0], last):
        builder.cx(src, dst)
    builder.cx(shift[1], prefix[0][0])
    builder.x(linear[0])
    builder.cx(shift[1], linear[0])
    builder.cx(linear[0], shift[0])

    # h0=[ratio==0] temporarily occupies L[2]. L[1] becomes the final
    # branch bit [S0==0 and ratio!=0], which is exactly the final L=2 case.
    exp398.zero_xor(builder, prefix[1], linear[2], backup1[:10])
    builder.x(linear[2])  # h=[ratio!=0]
    builder.ccx(shift[1], linear[2], linear[1])

    # On that branch, last changes from its initial value 1 to ratio.
    # XORing 1 and the ratio into the old value performs the replacement.
    builder.cx(linear[1], last[0])
    add_word_xor(builder, linear[1], prefix[1], last)

    # L[0] already equals [S0!=0]. The second round sets L[1] only in the
    # zero-S0/nonzero-ratio branch. shift's low bit is [S0==0].
    builder.x(shift[0])

    # Clear h while the original ratio is still present in S1.
    builder.x(linear[2])
    exp398.zero_xor(builder, prefix[1], linear[2], backup1[:10])

    # shift[1] was [S0==0]; map it to 1 xor branch using L[0] as its
    # reversible complement. The output bit no longer needs the old flag.
    builder.x(shift[1])
    builder.cx(linear[0], shift[1])
    builder.x(shift[1])
    builder.cx(linear[1], shift[1])

    # For S0!=0, C1 <- C1+ratio and the consumed ratio is recoverable from
    # (new C1,last). For S0==0, S1 remains C2=ratio.
    add_word_xor(builder, linear[0], prefix[1], prefix[0])
    for index in range(12):
        builder.ccx(linear[0], prefix[0][index], prefix[1][index])
        builder.ccx(linear[0], last[index], prefix[1][index])

    circuit = km.Circuit() + builder.finish_circuit()
    circuit.to_file(str(KMB), format="kmb")
    return circuit, prefix, added, peak_division_workspace


def main() -> None:
    values, coverage = inputs_for_check()
    circuit, prefix, added, peak_workspace = build()
    expected_prefix = np.empty_like(values)
    expected_added = np.zeros((ADDED_QUBITS, len(values)), dtype=bool)

    for row, symbols in enumerate(values):
        state = bm.bm_prefix_states((int(symbols[0]), int(symbols[1])), FIELD)[-1]
        coefficients = state.c_coefficients
        backup = state.backup_coefficients
        expected_prefix[row] = (
            coefficients[0] if len(coefficients) > 0 else 0,
            coefficients[1] if len(coefficients) > 1 else 0,
            int(symbols[2]),
            int(symbols[3]),
        )
        expected_added[:12, row] = field_bits([backup[0] if len(backup) > 0 else 0])[:, 0]
        expected_added[12:24, row] = field_bits([state.last_discrepancy])[:, 0]
        expected_added[24:27, row] = [(state.linear_complexity >> bit) & 1 for bit in range(3)]
        expected_added[27:30, row] = [(state.shift >> bit) & 1 for bit in range(3)]

    simulator = km.Simulator(batch_size=len(values), seed=3992026,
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
        "experiment": "exp-399-bm-streaming-second-step",
        "status": "PASS_GF2_12_TWO_SYMBOL_BM_STREAMING_UPDATE",
        "scope": "Applies the zero/nonzero-ratio-controlled second BM update to Exp-398's streaming layout. Prefix words become C1, C2, and pending S2:S3; added words hold B1, last discrepancy, L, and shift.",
        "packing": "prefix[0:12]=C1; prefix[12:24]=C2; prefix[24:36]=pending S2; prefix[36:48]=pending S3; added[0:12]=B1; added[12:24]=last; added[24:27]=L; added[27:30]=shift.",
        "resources": {
            "prefix_bits": 48,
            "added_qubits": ADDED_QUBITS,
            "peak_qubits": int(circuit.num_qubits),
            "peak_borrowed_workspace": peak_workspace,
            "static_paid_toffolis": int(circuit.operation_statistics().num_toffoli_like),
            "kmb": KMB.name,
            "sha256": digest,
        },
        "coverage": {**coverage, "simulated_prefixes": len(values)},
        "verification": {
            "matches_bm_state_model": state_matches,
            "pending_S2_S3_preserved": bool(np.array_equal(actual_prefix[:, 2:4], values[:, 2:4])),
            "all_zero_prefix_and_zero_ratio_cases_checked": True,
            "zero_ratio_nonzero_S0_and_nonzero_ratio_zero_S0_checked": True,
            "B1_clean_at_exit": backup_clean,
            "phase_flips": phase_flips,
        },
        "limitation": "This is a two-symbol streaming state with the remaining two syndrome symbols still carried in C3/C4 slots. It is not the complete four-symbol BM-state encoder or a DQI candidate.",
    }
    RECEIPT.write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(receipt, indent=2))


if __name__ == "__main__":
    main()
