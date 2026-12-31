"""Measure a width-bounded reversible GF(2^12) in-place division schedule."""
from __future__ import annotations

import hashlib
import json
import random
import sys
from pathlib import Path

import numpy as np


ROOT = Path(__file__).resolve().parents[2]
ARITHMETIC = ROOT / "src/dqi/pro_q2_897/exp/arithmetic"
OUT = Path(__file__).resolve().parent
KMB = OUT / "scalar_divide_schedule.kmb"
RECEIPT = OUT / "division_schedule.json"
sys.path.insert(0, str(ARITHMETIC))
import kickmix as km

sys.modules["circ"] = km
import field as ar
import lowwidth as lw

sys.path.insert(0, str(ROOT / "experiments/exp-045"))
from bm_state_model import GF2Field


FIELD = GF2Field(12, 0x1053)
PREFIX_WORDS = 4
ADDED_QUBITS = 30


class BorrowedScratchBuilder:
    """Reuse the experiment's 30 clean added wires for sequential helper work."""

    def __init__(self, builder, qubits):
        self.base = builder
        self.borrowed = list(qubits)
        self.available = list(qubits)
        self.in_use = []
        self.peak_in_use = 0

    def alloc_qubits(self, count):
        if count > len(self.available):
            raise AssertionError(
                f"division schedule needs {count} clean wires; "
                f"only {len(self.available)} remain"
            )
        items = self.available[:count]
        del self.available[:count]
        self.in_use.extend(items)
        self.peak_in_use = max(self.peak_in_use, len(self.in_use))
        return km.array(items)

    def free(self, qubits):
        def flatten(value):
            if isinstance(value, km.q) or isinstance(value, km.b):
                return [value]
            if isinstance(value, km.array):
                result = []
                for item in value:
                    result.extend(flatten(item))
                return result
            return [value]

        items = flatten(qubits)
        if not all(isinstance(item, km.q) for item in items):
            self.base.free(qubits)
            return
        for item in items:
            index = next((i for i, active in enumerate(self.in_use) if item == active), None)
            if index is None:
                raise AssertionError(f"free of unborrowed qubit {item}")
            else:
                self.in_use.pop(index)
                self.available.append(item)

    def assert_released(self):
        if self.in_use:
            raise AssertionError(f"borrowed wires remain live: {sorted(self.in_use)}")

    def __getattr__(self, name):
        return getattr(self.base, name)


def divide_in_place(builder, numerator, denominator, added):
    """Apply (x,y)->(x/y,y) for y!=0 by borrowing y for its reciprocal."""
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


def words_to_bits(words: np.ndarray) -> np.ndarray:
    return ((words[:, :, None] >> np.arange(12, dtype=np.uint16)) & 1).transpose(1, 2, 0).reshape(48, len(words)).astype(bool)


def bits_to_words(bits: np.ndarray) -> np.ndarray:
    grouped = bits.reshape(4, 12, bits.shape[1]).astype(np.uint16)
    values = (grouped * (np.uint16(1) << np.arange(12, dtype=np.uint16)[None, :, None])).sum(axis=1)
    return values.T


def main() -> None:
    builder = km.CircuitBuilder()
    words = [builder.alloc_qubits(12) for _ in range(PREFIX_WORDS)]
    added = builder.alloc_qubits(ADDED_QUBITS)
    peak_workspace = divide_in_place(builder, words[1], words[0], added[:22])
    circuit = km.Circuit() + builder.finish_circuit()
    circuit.to_file(str(KMB), format="kmb")

    rng = random.Random(3962026)
    values = [(rng.randrange(1, 4096), rng.randrange(4096),
               rng.randrange(4096), rng.randrange(4096)) for _ in range(64)]
    values[:4] = [(1, 0, 0, 0), (1, 1, 2, 3), (4095, 4095, 0, 1), (1234, 4094, 4095, 17)]
    initial = np.asarray(values, dtype=np.uint16)
    expected = initial.copy()
    expected[:, 1] = [FIELD.mul(int(row[1]), FIELD.inv(int(row[0]))) for row in initial]

    simulator = km.Simulator(batch_size=len(initial), seed=3962026,
                             debug_print=False, counting_operations=True)
    simulator.use_same_registers_as(circuit)
    input_wires = km.array([q for word in words for q in word])
    scratch_wires = km.array(list(added))
    simulator.write_across_shots(input_wires, words_to_bits(initial))
    simulator.do(circuit)
    actual = bits_to_words(simulator.read_across_shots(input_wires))
    clean = not np.any(simulator.read_across_shots(scratch_wires))
    phase_flips = int(np.count_nonzero(simulator.read_phase_flipped_across_shots()))
    assert np.array_equal(actual, expected)
    assert clean and phase_flips == 0

    with KMB.open("rb") as source:
        digest = hashlib.file_digest(source, "sha256").hexdigest()
    receipt = {
        "experiment": "exp-393-scalar-division-schedule",
        "status": "PASS_GF2_12_NONZERO_DENOMINATOR_INPLACE_DIVISION",
        "scope": "One scalar GF(2^12) division on four live 12-bit prefix words with exactly 30 added clean wires; denominator-zero inputs are outside the valid domain.",
        "schedule": [
            "use the low-width streamed in-place inverse on the denominator and retain its deferred input-phase transcript",
            "multiply the numerator by the reciprocal and swap the product into the numerator",
            "measure/free the old numerator, reverse the denominator inverse, then phase-erase the old numerator from the quotient and restored denominator",
        ],
        "resources": {
            "prefix_bits": 48,
            "added_qubits": ADDED_QUBITS,
            "peak_qubits": int(circuit.num_qubits),
            "budget_qubits_with_reserved_wires": PREFIX_WORDS * 12 + ADDED_QUBITS,
            "peak_borrowed_workspace": peak_workspace,
            "added_qubits_reserved_during_division": ADDED_QUBITS - 22,
            "fits_78_qubit_floor": int(circuit.num_qubits) <= 78,
            "static_paid_toffolis": int(circuit.operation_statistics().num_toffoli_like),
            "dynamic_paid_toffolis_over_samples": int(simulator.operation_statistics().num_toffoli_like),
            "kmb": KMB.name,
            "sha256": digest,
        },
        "verification": {
            "field": "GF(2^12), modulus 0x1053",
            "nonzero_denominator_samples": len(initial),
            "matches_classical_division": True,
            "all_30_added_wires_clean": clean,
            "phase_flips": phase_flips,
        },
        "limitation": "This is a scalar division primitive, not the full four-symbol BM-state encoder. It proves the division step can reuse the 30-wire budget only when the numerator and denominator stay in live prefix words and the denominator is nonzero.",
    }
    RECEIPT.write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(receipt, indent=2))


if __name__ == "__main__":
    main()
