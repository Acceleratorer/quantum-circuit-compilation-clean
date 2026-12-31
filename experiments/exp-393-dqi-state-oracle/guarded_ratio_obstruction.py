"""Measure the first all-domain BM-derived ratio step under Q=78."""
from __future__ import annotations

import hashlib
import json
import random
import sys
from pathlib import Path

import numpy as np


ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parent
KMB = OUT / "guarded_ratio_q82_reference.kmb"
RECEIPT = OUT / "guarded_ratio_obstruction.json"
sys.path.insert(0, str(ROOT / "src/dqi/pro_q2_897/exp/arithmetic"))
import kickmix as km

sys.modules["circ"] = km
sys.path.insert(0, str(OUT))
sys.path.insert(0, str(ROOT / "experiments/exp-045"))
import division_schedule as ds
from bm_state_model import GF2Field


FIELD = GF2Field(12, 0x1053)
INPUT_QUBITS = 48
DIVISION_PEAK_WORKSPACE = 22
PAYLOAD_QUBITS = 12
Q78_WORKSPACE = 78 - INPUT_QUBITS - PAYLOAD_QUBITS


def zero_xor(builder, word, target, ladder) -> None:
    """XOR [word=0] into target using caller-owned clean ladder bits."""
    assert len(word) == 12 and len(ladder) == 11
    builder.x(word)
    builder.ccx(word[0], word[1], ladder[0])
    for index in range(1, 11):
        builder.ccx(ladder[index - 1], word[index + 1], ladder[index])
    builder.cx(ladder[10], target)
    for index in reversed(range(1, 11)):
        builder.ccx(ladder[index - 1], word[index + 1], ladder[index])
    builder.ccx(word[0], word[1], ladder[0])
    builder.x(word)


def controlled_swap(builder, control, left, right) -> None:
    """Fredkin on field words: swap iff control=1, with one Toffoli per bit."""
    for a, b in zip(left, right):
        builder.cx(a, b)
        builder.ccx(control, b, a)
        builder.cx(a, b)


def build_added_width(added_width: int, kmb_path: Path | None = None):
    builder = km.CircuitBuilder()
    words = [builder.alloc_qubits(12) for _ in range(4)]
    added = builder.alloc_qubits(added_width)
    workspace = added[: added_width - PAYLOAD_QUBITS]
    payload = added[added_width - PAYLOAD_QUBITS :]

    # Save S1 only on the S0=0 branch, leaving a zero numerator for division.
    flag = workspace[11]
    zero_xor(builder, words[0], flag, workspace[:11])
    controlled_swap(builder, flag, words[1], payload)
    zero_xor(builder, words[0], flag, workspace[:11])

    peak_work = ds.divide_in_place(builder, words[1], words[0], workspace)
    circuit = km.Circuit() + builder.finish_circuit()
    if kmb_path is not None:
        circuit.to_file(str(kmb_path), format="kmb")
    return circuit, words, added, payload, peak_work


def sample_inputs() -> np.ndarray:
    rng = random.Random(3982026)
    rows = [tuple(rng.randrange(4096) for _ in range(4)) for _ in range(64)]
    rows[:8] = [
        (0, 0, 0, 0), (0, 1, 2, 3), (0, 4095, 0, 1), (1, 0, 0, 0),
        (1, 4095, 2, 3), (4095, 1, 4095, 0), (4095, 4095, 17, 23),
        (255, 256, 1023, 2047),
    ]
    return np.asarray(rows, dtype=np.uint16)


def main() -> None:
    # Under Q=78, twelve wires must hold the zero-denominator payload, leaving
    # only eighteen for division. Record the first failing allocation exactly.
    cap_failure = None
    try:
        build_added_width(30)
    except AssertionError as error:
        cap_failure = str(error)
    assert cap_failure is not None

    # The same schedule with the measured 22-wire divider pool provides the
    # smallest direct reference layout: 48 prefix + 12 payload + 22 workspace.
    circuit, words, added, payload, peak_work = build_added_width(34, KMB)
    values = sample_inputs()
    expected = values.copy()
    expected_payload = np.zeros(len(values), dtype=np.uint16)
    for index, row in enumerate(values):
        if row[0] == 0:
            expected[index, 1] = 0
            expected_payload[index] = row[1]
        else:
            expected[index, 1] = FIELD.mul(int(row[1]), FIELD.inv(int(row[0])))

    simulator = km.Simulator(batch_size=len(values), seed=3982026,
                             debug_print=False, counting_operations=True)
    simulator.use_same_registers_as(circuit)
    input_wires = km.array([qubit for word in words for qubit in word])
    simulator.write_across_shots(input_wires, ds.words_to_bits(values))
    simulator.do(circuit)
    actual = ds.bits_to_words(simulator.read_across_shots(input_wires))
    actual_payload_bits = simulator.read_across_shots(payload)

    # Decode the payload's 12 little-endian bits without reshaping unrelated words.
    payload_bits = np.asarray(actual_payload_bits, dtype=np.uint8).T
    actual_payload = (payload_bits * (1 << np.arange(12, dtype=np.uint16))).sum(axis=1)
    workspace_wires = km.array(list(added[: 34 - PAYLOAD_QUBITS]))
    workspace_clean = not np.any(simulator.read_across_shots(workspace_wires))
    phase_flips = int(np.count_nonzero(simulator.read_phase_flipped_across_shots()))
    assert np.array_equal(actual, expected)
    assert np.array_equal(actual_payload, expected_payload)
    assert workspace_clean and phase_flips == 0

    with KMB.open("rb") as source:
        digest = hashlib.file_digest(source, "sha256").hexdigest()
    receipt = {
        "experiment": "exp-393-guarded-ratio-obstruction",
        "status": "Q78_OBSTRUCTION_Q82_REFERENCE_PASS",
        "scope": "All-domain guarded first-ratio step: for S0=0, preserve S1 in a 12-bit payload and clear the numerator; then divide S1 by S0. This is a necessary BM-derived component, not the complete state encoder.",
        "map": {
            "S0_nonzero": "S1 <- S1/S0; payload <- 0",
            "S0_zero": "S1 <- 0; payload <- original S1",
            "S0_S2_S3": "unchanged",
        },
        "q78_attempt": {
            "input_bits": INPUT_QUBITS,
            "payload_bits_for_zero_denominator": PAYLOAD_QUBITS,
            "available_division_workspace": Q78_WORKSPACE,
            "measured_division_workspace_required": DIVISION_PEAK_WORKSPACE,
            "resource_gap_qubits": DIVISION_PEAK_WORKSPACE - Q78_WORKSPACE,
            "first_obstruction": cap_failure,
            "estimated_minimum_Q_for_this_schedule": INPUT_QUBITS + PAYLOAD_QUBITS + DIVISION_PEAK_WORKSPACE,
        },
        "q82_reference": {
            "peak_qubits": int(circuit.num_qubits),
            "prefix_bits": INPUT_QUBITS,
            "added_qubits": 34,
            "payload_bits": PAYLOAD_QUBITS,
            "peak_division_workspace": peak_work,
            "static_paid_toffolis": int(circuit.operation_statistics().num_toffoli_like),
            "dynamic_paid_toffolis_over_samples": int(simulator.operation_statistics().num_toffoli_like),
            "kmb": KMB.name,
            "sha256": digest,
        },
        "verification": {
            "field": "GF(2^12), modulus 0x1053",
            "samples": len(values),
            "zero_denominator_cases": int(np.count_nonzero(values[:, 0] == 0)),
            "nonzero_denominator_cases": int(np.count_nonzero(values[:, 0] != 0)),
            "input_words_match_expected": True,
            "exceptional_payload_matches_original_S1": True,
            "all_division_workspace_clean": workspace_clean,
            "phase_flips": phase_flips,
        },
        "limitation": "The Q=78 failure is specific to this measured schedule, which preserves S1 in a full 12-bit payload and reserves 22 workspace wires for streamed division. A branch-controlled divider that reuses payload wires in the S0!=0 branch might reduce the gap; no impossibility proof is claimed. The remaining BM coefficients, B1, last discrepancy, L, and shift are not computed here.",
    }
    RECEIPT.write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(receipt, indent=2))


if __name__ == "__main__":
    main()
