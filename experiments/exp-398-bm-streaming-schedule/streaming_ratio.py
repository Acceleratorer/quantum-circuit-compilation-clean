"""Measure the first GF(2^12) streaming BM state and next ratio in place."""
from __future__ import annotations

import hashlib
import importlib.util
import json
import sys
from pathlib import Path

import numpy as np


ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parent
ARITHMETIC = ROOT / "src/dqi/pro_q2_897/exp/arithmetic"
MODEL = ROOT / "experiments/exp-045/bm_state_model.py"
KMB = OUT / "streaming_ratio.kmb"
RECEIPT = OUT / "result.json"
sys.path.insert(0, str(ARITHMETIC))
import kickmix as km
sys.modules["circ"] = km
import field as ar
import lowwidth as lw

spec = importlib.util.spec_from_file_location("exp045_bm_state_model", MODEL)
assert spec and spec.loader
bm = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = bm
spec.loader.exec_module(bm)
FIELD = bm.GF2Field(12, 0x1053)

PREFIX_WORDS = 4
ADDED_QUBITS = 30


def zero_xor(builder, word, target, ladder) -> None:
    """XOR [word == 0] into target using ten borrowed, clean ladder wires."""
    builder.x(word)
    builder.ccx(word[0], word[1], ladder[0])
    for index in range(1, 10):
        builder.ccx(ladder[index - 1], word[index + 1], ladder[index])
    builder.ccx(ladder[9], word[11], target)
    for index in reversed(range(10)):
        if index:
            builder.ccx(ladder[index - 1], word[index + 1], ladder[index])
        else:
            builder.ccx(word[0], word[1], ladder[0])
    builder.x(word)


def words_to_bits(words: np.ndarray) -> np.ndarray:
    return ((words[:, :, None] >> np.arange(12, dtype=np.uint16)) & 1).transpose(1, 2, 0).reshape(48, len(words)).astype(bool)


def bits_to_words(bits: np.ndarray) -> np.ndarray:
    grouped = bits.reshape(PREFIX_WORDS, 12, bits.shape[1]).astype(np.uint16)
    return ((grouped * (np.uint16(1) << np.arange(12, dtype=np.uint16)[None, :, None])).sum(axis=1)).T


def inputs_for_check() -> np.ndarray:
    values = np.arange(FIELD.order, dtype=np.uint16)
    rows = np.column_stack(
        (
            values,
            (values * np.uint16(257) + 19) & np.uint16(0xFFF),
            values ^ np.uint16(0xA55),
            (values * np.uint16(911) + 7) & np.uint16(0xFFF),
        )
    )
    edge_cases = [(0, 0, 0, 0), (0, 1, 2, 3), (1, 1, 2, 3),
                  (1, 0, 0, 0), (4095, 4095, 4095, 4095)]
    edge_cases.extend((s0, FIELD.mul(s0, s0), 7, 9) for s0 in (0, 1, 2, 4095))
    return np.vstack((np.asarray(edge_cases, dtype=np.uint16), rows))


class BorrowedScratchBuilder:
    """Reuse an explicit set of clean added wires for serial helper work."""

    def __init__(self, builder, qubits):
        self.base = builder
        self.available = list(qubits)
        self.in_use = []
        self.peak_in_use = 0

    def alloc_qubits(self, count):
        if count > len(self.available):
            raise AssertionError(f"need {count} clean wires; only {len(self.available)} remain")
        items = self.available[:count]
        del self.available[:count]
        self.in_use.extend(items)
        self.peak_in_use = max(self.peak_in_use, len(self.in_use))
        return km.array(items)

    def free(self, qubits):
        def flatten(value):
            if isinstance(value, (km.q, km.b)):
                return [value]
            if isinstance(value, km.array):
                return [item for part in value for item in flatten(part)]
            return [value]

        items = flatten(qubits)
        if not all(isinstance(item, km.q) for item in items):
            self.base.free(qubits)
            return
        for item in items:
            index = next((i for i, active in enumerate(self.in_use) if item == active), None)
            if index is None:
                raise AssertionError(f"free of unborrowed qubit {item}")
            self.in_use.pop(index)
            self.available.append(item)

    def assert_released(self):
        if self.in_use:
            raise AssertionError(f"borrowed wires remain live: {self.in_use}")

    def __getattr__(self, name):
        return getattr(self.base, name)


def divide_in_place(builder, numerator, denominator, added):
    """Apply (x,y)->(x/y,y) for nonzero y with 22 borrowed clean wires."""
    work = BorrowedScratchBuilder(builder, added)
    transcript = lw.inverse_stream_forward(work, denominator)
    product = work.alloc_qubits(12)
    ar.mul_xor(work, numerator, denominator, product)
    builder.swap(numerator, product)
    old_input_mask = builder.alloc_bits(12)
    builder.hmr(product, old_input_mask)
    work.free(product)
    ar.inverse_inplace_reverse(work, denominator, transcript)
    ar.phase_product(work, numerator, denominator, old_input_mask)
    builder.free(old_input_mask)
    work.assert_released()
    return work.peak_in_use


def main() -> None:
    builder = km.CircuitBuilder()
    prefix = [builder.alloc_qubits(12) for _ in range(PREFIX_WORDS)]
    added = builder.alloc_qubits(ADDED_QUBITS)

    # The first BM round stores C1 directly in S0. The next discrepancy is
    # S1 + C1*S0 = S1 + S0^2; normalize it by the nonzero last discrepancy
    # (S0 for nonzero S0, otherwise 1). Store the first round's scalar state
    # and keep S2:S3 pending. B1 and last temporarily lend 22 wires to divide.
    backup1 = added[:12]
    last = added[12:24]
    linear = added[24:27]
    shift = added[27:30]
    zero_xor(builder, prefix[0], shift[1], backup1[:10])
    ar.linear_xor(builder, prefix[0], prefix[1], ar.square_columns(12))
    builder.cx(shift[1], prefix[0][0])  # denominator is S0, or 1 when S0=0
    peak_division_workspace = divide_in_place(builder, prefix[1], prefix[0], added[:22])
    for src, dst in zip(prefix[0], last):
        builder.cx(src, dst)  # record the nonzero denominator as last discrepancy
    builder.cx(shift[1], prefix[0][0])  # restore the original S0/C1
    builder.x(linear[0])
    builder.cx(shift[1], linear[0])  # L=1 iff the first discrepancy is nonzero
    builder.cx(linear[0], shift[0])  # shift=1 for nonzero, 2 for zero

    circuit = km.Circuit() + builder.finish_circuit()
    circuit.to_file(str(KMB), format="kmb")

    values = inputs_for_check()
    expected_added = np.zeros((ADDED_QUBITS, len(values)), dtype=bool)
    expected_prefix = values.copy()
    for row, symbols in enumerate(values):
        first_state = bm.bm_prefix_states((int(symbols[0]),), FIELD)[-1]
        states = bm.bm_prefix_states((int(symbols[0]), int(symbols[1])), FIELD)
        assert first_state.c_coefficients == ((int(symbols[0]),) if symbols[0] else ())
        assert first_state.backup_coefficients == ()
        discrepancy = int(symbols[1]) ^ FIELD.mul(int(symbols[0]), int(symbols[0]))
        ratio = FIELD.mul(discrepancy, FIELD.inv(first_state.last_discrepancy))
        expected_prefix[row, 1] = ratio
        assert states[1].last_discrepancy == first_state.last_discrepancy
        last_bits = ((first_state.last_discrepancy >> np.arange(12)) & 1).astype(bool)
        expected_added[12:24, row] = last_bits
        expected_added[24:27, row] = [(first_state.linear_complexity >> bit) & 1 for bit in range(3)]
        expected_added[27:30, row] = [(first_state.shift >> bit) & 1 for bit in range(3)]

    simulator = km.Simulator(batch_size=len(values), seed=3982026,
                             debug_print=False, counting_operations=True)
    simulator.use_same_registers_as(circuit)
    prefix_wires = km.array([q for word in prefix for q in word])
    added_wires = km.array(list(added))
    simulator.write_across_shots(prefix_wires, words_to_bits(values))
    simulator.do(circuit)
    actual_prefix = bits_to_words(simulator.read_across_shots(prefix_wires))
    actual_added = simulator.read_across_shots(added_wires)
    phase_flips = int(np.count_nonzero(simulator.read_phase_flipped_across_shots()))
    prefix_matches = np.array_equal(actual_prefix, expected_prefix)
    state_matches = np.array_equal(actual_added, expected_added)
    clean_scratch = not np.any(actual_added[:12])
    assert prefix_matches and state_matches and clean_scratch and phase_flips == 0

    with KMB.open("rb") as source:
        digest = hashlib.file_digest(source, "sha256").hexdigest()
    receipt = {
        "experiment": "exp-398-bm-streaming-schedule",
        "status": "PASS_GF2_12_STREAMING_FIRST_STATE_AND_NEXT_RATIO",
        "scope": "Exact streaming BM state through S0 plus the normalized discrepancy ratio for S1, on a 48-bit four-symbol prefix and 30 added wires. S0 remains C1; S1 is replaced by (S1 + S0^2)/last, while S2:S3 remain pending. The zero-denominator branch uses last=1, so the in-place divider's denominator is nonzero over the full input domain.",
        "packing": "S0 register is C1; S1 register is the normalized S1 discrepancy; added[0:12]=clean B1; added[12:24]=last discrepancy; added[24:27]=L little-endian; added[27:30]=shift little-endian.",
        "resources": {
            "prefix_bits": 48,
            "added_qubits": ADDED_QUBITS,
            "peak_qubits": int(circuit.num_qubits),
            "peak_borrowed_workspace": peak_division_workspace,
            "static_paid_toffolis": int(circuit.operation_statistics().num_toffoli_like),
            "kmb": KMB.name,
            "sha256": digest,
        },
        "verification": {
            "gf2_12_first_symbol_values_exhaustive": FIELD.order,
            "prefix_matches_model_derived_ratio_and_preserves_suffix": prefix_matches,
            "BM_model_first_round_and_next_ratio_match": state_matches,
            "all_zero_prefix_checked": bool(np.array_equal(values[0], np.zeros(4, dtype=np.uint16))),
            "zero_discrepancy_with_nonzero_pending_suffix_checked": bool(any(
                row[0] == 0 and row[1] != 0 for row in values
            )),
            "zero_next_discrepancy_checked": bool(any(
                (int(row[1]) ^ FIELD.mul(int(row[0]), int(row[0]))) == 0 for row in values
            )),
            "B1_clean_at_exit_and_division_workspace_output_matches": clean_scratch and state_matches,
            "phase_flips": phase_flips,
        },
        "limitation": "The S1 discrepancy ratio is computed, but its zero/nonzero-controlled polynomial update and L/B/shift/last update are not implemented. This is not the complete four-symbol BM map or a candidate submission.",
    }
    RECEIPT.write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(receipt, indent=2))


if __name__ == "__main__":
    main()
