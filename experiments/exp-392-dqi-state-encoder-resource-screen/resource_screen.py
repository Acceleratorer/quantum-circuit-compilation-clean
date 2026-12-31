"""Measure Kickmix primitives used by a possible four-symbol BM state encoder.

This screen does not build the encoder. It records exact isolated primitive
costs and a hand-counted BM arithmetic subtotal with its omitted costs called
out explicitly.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
ARITHMETIC = ROOT / "src/dqi/pro_q2_897/exp/arithmetic"
RECEIPT = ROOT / "evals/2026-12-31-exp392-dqi-state-encoder-resource-screen.json"
sys.path.insert(0, str(ARITHMETIC))

import kickmix as km

sys.modules["circ"] = km
import field as ar


def zero_xor(builder, word, target) -> None:
    """XOR [word == 0] into target using a clean AND ladder."""
    builder.x(word)
    ladder = builder.alloc_qubits(10)
    builder.ccx(word[0], word[1], ladder[0])
    for index in range(1, 10):
        builder.ccx(ladder[index - 1], word[index + 1], ladder[index])
    builder.ccx(ladder[9], word[11], target)
    for index in reversed(range(10)):
        if index:
            builder.ccx(ladder[index - 1], word[index + 1], ladder[index])
        else:
            builder.ccx(word[0], word[1], ladder[index])
    builder.x(word)
    builder.free(ladder)


def measure(name: str, builder, live_bits: int, description: str) -> dict[str, object]:
    circuit = builder.finish_circuit()
    return {
        "name": name,
        "description": description,
        "qubits_high_water": int(circuit.num_qubits),
        "live_data_bits": live_bits,
        "extra_qubits_high_water": int(circuit.num_qubits) - live_bits,
        "paid_toffolis": int(circuit.operation_statistics().num_toffoli_like),
        "operations": len(circuit),
    }


def measure_primitives() -> list[dict[str, object]]:
    results = []

    builder = km.CircuitBuilder()
    left = builder.alloc_qubits(12)
    right = builder.alloc_qubits(12)
    target = builder.alloc_qubits(12)
    ar.mul_xor(builder, left, right, target)
    results.append(measure("gf12_mul_disjoint", builder, 36, "Clean XOR product with disjoint inputs and target."))

    builder = km.CircuitBuilder()
    word = builder.alloc_qubits(12)
    target = builder.alloc_qubits(12)
    ar.mul_xor(builder, word, word, target)
    results.append(measure("gf12_mul_overlapping_inputs", builder, 24, "Clean XOR square-like product with both inputs aliased."))

    builder = km.CircuitBuilder()
    word = builder.alloc_qubits(12)
    inverse = ar.inverse(builder, word)
    results.append(measure("gf12_inverse", builder, 24, "Clean out-of-place inverse; returned target remains live."))

    builder = km.CircuitBuilder()
    word = builder.alloc_qubits(12)
    inverse = ar.inverse(builder, word)
    ar.erase_inverse(builder, word, inverse)
    builder.free(inverse)
    results.append(measure("gf12_inverse_and_erase", builder, 12, "Out-of-place inverse followed by the repository phase-aware erasure."))

    builder = km.CircuitBuilder()
    word = builder.alloc_qubits(12)
    flag = builder.alloc_qubits(1)[0]
    zero_xor(builder, word, flag)
    results.append(measure("gf12_zero_flag_compute", builder, 13, "XOR [word == 0] into one clean flag; ladder uncomputed."))

    builder = km.CircuitBuilder()
    word = builder.alloc_qubits(12)
    flag = builder.alloc_qubits(1)[0]
    zero_xor(builder, word, flag)
    zero_xor(builder, word, flag)
    results.append(measure("gf12_zero_flag_compute_uncompute", builder, 13, "Compute and erase one zero predicate with the same clean ladder."))

    builder = km.CircuitBuilder()
    control = builder.alloc_qubits(1)[0]
    source = builder.alloc_qubits(12)
    target = builder.alloc_qubits(12)
    for source_bit, target_bit in zip(source, target):
        builder.ccx(control, source_bit, target_bit)
    results.append(measure("controlled_word_xor", builder, 25, "One controlled XOR of a 12-bit word into a disjoint target."))

    builder = km.CircuitBuilder()
    control = builder.alloc_qubits(1)[0]
    left = builder.alloc_qubits(12)
    right = builder.alloc_qubits(12)
    for left_bit, right_bit in zip(left, right):
        builder.cx(left_bit, right_bit)
        builder.ccx(control, right_bit, left_bit)
        builder.cx(left_bit, right_bit)
    results.append(measure("controlled_word_swap", builder, 25, "Fredkin decomposition per bit: CX, CCX, CX."))

    return results


def measure_existing_prefix_codec() -> dict[str, object]:
    source = ROOT / "experiments/exp-381-dqi-inplace-prefix3-code/inplace_codec.py"
    namespace: dict[str, object] = {
        "__name__": "exp381_resource_import",
        "__file__": str(source),
    }
    exec(compile(source.read_text(encoding="utf-8"), str(source), "exec"), namespace)
    builder = km.CircuitBuilder()
    words = [builder.alloc_qubits(12) for _ in range(3)]
    namespace["scale_pair_in_place"](builder, words[0], words[1], decode=False)
    circuit = builder.finish_circuit()
    return {
        "name": "exp381_pair_codec",
        "qubits_high_water": int(circuit.num_qubits),
        "live_prefix_bits": 36,
        "extra_qubits_high_water": int(circuit.num_qubits) - 36,
        "paid_toffolis": int(circuit.operation_statistics().num_toffoli_like),
        "interpretation": "Exact existing in-place prefix codec. It keeps all 36 data bits and uses 38 extra qubits, so it does not fit the 30-qubit scratch allowance of the Q=78 four-symbol state target.",
    }


def main() -> None:
    primitives = measure_primitives()
    receipt = {
        "experiment": "exp-392",
        "status": "RESOURCE_SCREEN_ONLY_NO_ENCODER",
        "field": "GF(2^12), polynomial modulus 0x1053",
        "target": {
            "four_symbol_prefix_bits": 48,
            "complete_bm_state_bits": 78,
            "live_syndrome_bank_bits": 840,
            "information_floor_with_inplace_state": 870,
            "workspace_budget_under_900_qubits": 30,
        },
        "exact_native_primitive_measurements": primitives,
        "existing_inplace_prefix_codec": measure_existing_prefix_codec(),
        "hand_counted_schedule_estimate": {
            "status": "HEURISTIC_SUBTOTAL_NOT_A_CIRCUIT_COST",
            "assumption": "Four BM rounds through S3: at most four field products in discrepancies, three ratio products, one nonconstant backup-coefficient product, three inverse calls, and four 12-bit zero-predicate computations with clean ladder uncompute.",
            "cost_terms": {
                "field_products": 8,
                "field_product_toffolis_each": 42,
                "inverse_calls": 3,
                "inverse_toffolis_each": 66,
                "separate_inverse_erasure_calls": 3,
                "inverse_erasure_toffolis_each": 45,
                "zero_predicate_calls": 4,
                "zero_predicate_toffolis_each": 21,
                "separate_predicate_uncompute_calls": 4,
                "separate_predicate_uncompute_toffolis_each": 21,
            },
            "arithmetic_and_zero_test_subtotal_toffolis": 618,
            "subtotal_including_separate_cleanup_toffolis": 837,
            "omitted_costs": [
                "controlled updates to B, last discrepancy, linear complexity, and shift",
                "workspace for live factors and old-C snapshots",
                "cleanup or uncomputation of intermediate field values",
                "the reversible overwrite schedule that maps 48 prefix bits to 78 state bits",
                "full DQI recurrence, verifier behavior, and score impact",
            ],
            "interpretation": "The 618T subtotal counts inverse and predicate computes only. The 837T figure adds three separate 45T inverse erasures and four 21T predicate erasures. Both are planning signals only, neither is a proven upper bound or evidence that the encoder fits in 30 added qubits.",
        },
        "conclusion": "The existing primitive library provides useful exact costs, but the repository has no demonstrated <=30-added-qubit in-place four-symbol BM-state encoder. This screen proves no impossibility and produces no score improvement.",
    }
    payload = json.dumps(receipt, indent=2) + "\n"
    RECEIPT.parent.mkdir(parents=True, exist_ok=True)
    RECEIPT.write_text(payload, encoding="utf-8")
    print(payload, end="")


if __name__ == "__main__":
    main()
