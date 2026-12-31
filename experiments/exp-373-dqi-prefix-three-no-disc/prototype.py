"""Partial three-symbol BM prefix interface, omitting C3 and last discrepancy.

This leaves all 70 syndrome words intact and XORs C1, C2, L, and shift-1 after
S0,S1,S2 into 28 output bits. It is not a full BM recurrence or decoder.
"""
from __future__ import annotations

import hashlib
import importlib.util
import json
import random
import sys
from pathlib import Path

import numpy as np


ROOT = Path(__file__).resolve().parents[2]
ARITHMETIC = ROOT / "src/dqi/pro_q2_897/exp/arithmetic"
BM_MODEL = ROOT / "experiments/exp-045/bm_state_model.py"
RECEIPT = ROOT / "evals/2026-12-31-exp373-dqi-prefix-three-no-disc.json"
OUT = Path(__file__).resolve().parent

sys.path.insert(0, str(ARITHMETIC))
import kickmix as km

sys.modules["circ"] = km
import field as ar

SPEC = importlib.util.spec_from_file_location("exp045_bm_state_model", BM_MODEL)
assert SPEC and SPEC.loader
bm = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = bm
SPEC.loader.exec_module(bm)
FIELD = bm.GF2Field(12, 0x1053)


def zero_xor(builder, word, target) -> None:
    """XOR [word == 0] into target, with clean, unitary Toffoli scratch."""
    builder.x(word)
    ladder = builder.alloc_qubits(10)
    builder.ccx(word[0], word[1], ladder[0])
    for i in range(1, 10):
        builder.ccx(ladder[i - 1], word[i + 1], ladder[i])
    builder.ccx(ladder[9], word[11], target)
    for i in reversed(range(10)):
        if i:
            builder.ccx(ladder[i - 1], word[i + 1], ladder[i])
        else:
            builder.ccx(word[0], word[1], ladder[0])
    builder.x(word)
    builder.free(ladder)


def prefix3_partial_xor(builder, syndrome, c1, c2, linear_complexity, shift_code) -> None:
    """XOR C1,C2,L,shift-1 after three symbols into output words.

    C3 and last discrepancy are omitted and recoverable from the live prefix.
    The 2-bit shift encoding stores m-1 because m ranges from 1 through 4.
    """
    s0, s1, s2 = syndrome[:12], syndrome[12:24], syndrome[24:36]
    square = ar.square_columns(12)
    square_inverse = ar.inverse_columns(square)

    # For S0 != 0, C1=S1/S0 and C2=S2/S0+(S1/S0)^2.
    inverse_s0 = ar.inverse(builder, s0)
    ar.mul_xor(builder, s1, inverse_s0, c1)
    ar.mul_xor(builder, s2, inverse_s0, c2)
    ar.linear_inplace(builder, s1, square)
    ar.linear_inplace(builder, inverse_s0, square)
    ar.mul_xor(builder, s1, inverse_s0, c2)
    ar.linear_inplace(builder, inverse_s0, square_inverse)
    ar.linear_inplace(builder, s1, square_inverse)

    z0 = builder.alloc_qubits(1)[0]
    zero_xor(builder, s0, z0)
    for i in range(12):
        builder.ccx(z0, s1[i], c2[i])
    ar.erase_inverse(builder, s0, inverse_s0)
    builder.free(inverse_s0)

    # When S0=0,S1!=0, C1=S2/S1; inv(S1)=0 handles S1=0.
    inverse_s1 = ar.inverse(builder, s1)
    masked_s2 = builder.alloc_qubits(12)
    for i in range(12):
        builder.ccx(z0, s2[i], masked_s2[i])
    ar.mul_xor(builder, masked_s2, inverse_s1, c1)
    for i in range(12):
        builder.ccx(z0, s2[i], masked_s2[i])
    builder.free(masked_s2)
    ar.erase_inverse(builder, s1, inverse_s1)
    builder.free(inverse_s1)

    z1 = builder.alloc_qubits(1)[0]
    z2 = builder.alloc_qubits(1)[0]
    g = builder.alloc_qubits(12)
    zg = builder.alloc_qubits(1)[0]
    ar.mul_xor(builder, s0, s2, g)
    ar.linear_xor(builder, s1, g, square)
    zero_xor(builder, s1, z1)
    zero_xor(builder, s2, z2)
    zero_xor(builder, g, zg)

    # L0 = (!z0 & zg) | (z0 & z1 & !z2).
    builder.x(z0)
    builder.ccx(z0, zg, linear_complexity[0])
    builder.x(z0)
    control = builder.alloc_qubits(1)[0]
    builder.x(z2)
    builder.ccx(z0, z1, control)
    builder.ccx(control, z2, linear_complexity[0])
    builder.ccx(z0, z1, control)
    builder.x(z2)

    # L1 = (z0 & !z1) | (z0 & z1 & !z2) | (!z0 & !zg).
    builder.x(z1)
    builder.ccx(z0, z1, linear_complexity[1])
    builder.x(z1)
    builder.x(z2)
    builder.ccx(z0, z1, control)
    builder.ccx(control, z2, linear_complexity[1])
    builder.ccx(z0, z1, control)
    builder.x(z2)
    builder.x(z0)
    builder.x(zg)
    builder.ccx(z0, zg, linear_complexity[1])
    builder.x(zg)
    builder.x(z0)

    # shift_code = m-1: bit0=(z0&!z1)|(z0&z1&z2);
    # bit1=(z0&z1&z2)|(!z0&zg).
    builder.x(z1)
    builder.ccx(z0, z1, shift_code[0])
    builder.x(z1)
    builder.ccx(z0, z1, control)
    builder.ccx(control, z2, shift_code[0])
    builder.ccx(z0, z1, control)
    builder.ccx(z0, z1, control)
    builder.ccx(control, z2, shift_code[1])
    builder.ccx(z0, z1, control)
    builder.x(z0)
    builder.ccx(z0, zg, shift_code[1])
    builder.x(z0)
    builder.free(control)

    zero_xor(builder, g, zg)
    ar.linear_xor(builder, s1, g, square)
    ar.mul_xor(builder, s0, s2, g)
    builder.free(g)
    zero_xor(builder, s1, z1)
    zero_xor(builder, s2, z2)
    zero_xor(builder, s0, z0)
    builder.free([z0, z1, z2, zg])


def metadata() -> str:
    lines: list[str] = []
    for i in range(70):
        lines.append(f'REGISTER r{i} "S{i}"')
        lines.extend(f"APPEND_TO_REGISTER q{12 * i + j} r{i}" for j in range(12))
    q = 840
    for index, (name, width) in enumerate(zip(("C1", "C2", "L", "shift_minus_1"), (12, 12, 2, 2))):
        r = 70 + index
        lines.append(f'REGISTER r{r} "{name}"')
        lines.extend(f"APPEND_TO_REGISTER q{q + j} r{r}" for j in range(width))
        q += width
    return "\n".join(lines)


def build(roundtrip: bool, target: Path):
    builder = km.CircuitBuilder()
    syndrome = builder.alloc_qubits(840)
    c1 = builder.alloc_qubits(12)
    c2 = builder.alloc_qubits(12)
    linear_complexity = builder.alloc_qubits(2)
    shift = builder.alloc_qubits(2)
    outputs = [c1, c2, linear_complexity, shift]
    prefix3_partial_xor(builder, syndrome, *outputs)
    if roundtrip:
        prefix3_partial_xor(builder, syndrome, *outputs)
    circuit = km.Circuit(metadata()) + builder.finish_circuit()
    circuit.to_file(str(target), format="kmb")
    digest = hashlib.file_digest(target.open("rb"), "sha256").hexdigest()
    return circuit, syndrome, outputs, digest


def words_to_bits(words: np.ndarray) -> np.ndarray:
    return ((words[:, :, None] >> np.arange(12, dtype=np.uint16)) & 1).transpose(1, 2, 0).reshape(840, len(words)).astype(bool)


def partial_state_bits(state) -> list[bool]:
    c = list(state.c_coefficients) + [0, 0]
    return (
        [bool((c[0] >> i) & 1) for i in range(12)]
        + [bool((c[1] >> i) & 1) for i in range(12)]
        + [bool((state.linear_complexity >> i) & 1) for i in range(2)]
        + [bool(((state.shift - 1) >> i) & 1) for i in range(2)]
    )


def simulator_check(circuit, syndrome, outputs, values: np.ndarray):
    sim = km.Simulator(batch_size=len(values), seed=3672026, debug_print=False, counting_operations=True)
    sim.use_same_registers_as(circuit)
    all_qubits = km.array(list(syndrome) + [q for reg in outputs for q in reg])
    input_bits = words_to_bits(values)
    output_bits = np.zeros((28, len(values)), dtype=bool)
    sim.write_across_shots(all_qubits, np.vstack((input_bits, output_bits)))
    sim.do(circuit)
    output = sim.read_across_shots(km.array([q for reg in outputs for q in reg]))
    phases = sim.read_phase_flipped_across_shots()
    restored = sim.read_across_shots(km.array(list(syndrome)))
    scratch = sim.read_across_shots(
        km.array([km.q(q) for q in range(840 + sum(len(reg) for reg in outputs), circuit.num_qubits)])
    )
    paid = int(sim.operation_statistics().num_toffoli_like)
    return output, restored, phases, paid, not np.any(scratch)


def main() -> None:
    rng = random.Random(3732026)
    cases = [
        (0, 0, 0), (0, 0, 1), (0, 0, 4095), (0, 1, 0),
        (0, 1, 1), (0, 1, 4095), (1, 0, 0), (1, 1, 0),
        (1, 1, 1), (1, 4095, 0), (0x0234, 4095, 0x0101),
        (4095, 0x0234, 0x0abc),
    ]
    cases.extend((rng.randrange(4096), rng.randrange(4096), rng.randrange(4096)) for _ in range(52))
    values = np.array([[a, b, c, *[rng.randrange(4096) for _ in range(67)]] for a, b, c in cases], dtype=np.uint16)

    forward_path = OUT / "prefix3_forward.kmb"
    forward, syndrome, outputs, forward_sha = build(False, forward_path)
    out, restored, phase, dynamic_paid, scratch_clean = simulator_check(forward, syndrome, outputs, values)
    states = [bm.bm_prefix_states([int(row[0]), int(row[1]), int(row[2])], FIELD)[-1] for row in values]
    expected = np.stack([partial_state_bits(state) for state in states], axis=1)
    for row, state in zip(values, states):
        coefficients = list(state.c_coefficients) + [0, 0, 0]
        expected_c3 = int(row[2]) if int(row[0]) == int(row[1]) == 0 else 0
        assert coefficients[2] == expected_c3
    if not np.array_equal(out, expected):
        mismatches = np.flatnonzero(np.any(out != expected, axis=0))[:8]
        print("prefix mismatches", [(int(i), out[:, i].astype(int).tolist(), expected[:, i].astype(int).tolist()) for i in mismatches])
        raise AssertionError("native partial three-symbol BM state differs from classical reference")
    assert np.array_equal(restored, words_to_bits(values))
    assert not np.any(phase), int(np.count_nonzero(phase))
    assert scratch_clean

    roundtrip_path = OUT / "prefix3_roundtrip.kmb"
    roundtrip, syndrome2, outputs2, roundtrip_sha = build(True, roundtrip_path)
    out2, restored2, phase2, roundtrip_paid, scratch_clean2 = simulator_check(roundtrip, syndrome2, outputs2, values)
    assert not np.any(out2)
    assert np.array_equal(restored2, words_to_bits(values))
    assert not np.any(phase2), int(np.count_nonzero(phase2))
    assert scratch_clean2

    fits_q_cap = int(forward.num_qubits) <= 900
    receipt = {
        "experiment": "exp-373",
        "status": "PASS_THREE_SYMBOL_PARTIAL_INTERFACE" if fits_q_cap else "PASS_SEMANTICS_QCAP_FAIL",
        "scope": "native reversible extraction of C1,C2,L,shift-1 after S0,S1,S2; C3 and last discrepancy omitted; not a full BM recurrence or decoder",
        "source_pins": {
            "pr246": "f88814465d71ec05d9585efb78a7da1aca560e8d",
            "pr247": "945c1a3ea8f34d0fb007dce04833a5a296842590",
            "local_dqi_kit_hash": "b3354f60e459dcebe67910363e96498f8bb0aa7f699bc016ef962015c3732fd6",
        },
        "prefix_input": "70 GF(2^12) syndrome words; only S0,S1,S2 feed the three-symbol block",
        "packed_state_outputs": ["C1", "C2", "L[1:0]", "shift_minus_1[1:0]"],
        "omitted_fields": {
            "C3": {
                "recoverable_from_live_inputs": True,
                "formula": "S2 if S0=0 and S1=0, else 0",
                "output_qubits_saved": 12,
            },
            "last_discrepancy": {
                "recoverable_from_live_inputs": True,
                "method": "rerun the three-symbol BM prefix classically",
                "output_qubits_saved": 12,
            },
        },
        "classical_reference": "experiments/exp-045/bm_state_model.py",
        "synthesis_gate_status": {
            "native_kmb_build": "PASS",
            "remaining_prefix_outputs": f"PASS_{len(values)}_CASES",
            "forward_inverse_cleanup_and_phase": "PASS" if scratch_clean and scratch_clean2 else "FAIL_SCRATCH_CLEANUP",
            "q_cap_900": "PASS" if fits_q_cap else f"FAIL_{forward.num_qubits - 900}_OVER",
        },
        "native_checks": {
            "cases": len(values),
            "verification_command": "..\\..\\.venv\\Scripts\\python.exe experiments/exp-373-dqi-prefix-three-no-disc/prototype.py",
            "remaining_outputs_match_bm_reference": True,
            "omitted_C3_recovery_matches_bm_reference": True,
            "syndrome_words_restored_forward": True,
            "roundtrip_outputs_clean": True,
            "roundtrip_syndrome_words_restored": True,
            "scratch_clean_forward": scratch_clean,
            "scratch_clean_roundtrip": scratch_clean2,
            "phase_flips_forward": int(np.count_nonzero(phase)),
            "phase_flips_roundtrip": int(np.count_nonzero(phase2)),
            "invalid_D_behavior": "not applicable: no D locator or H frame is constructed by this partial three-symbol interface",
        },
        "forward": {
            "kmb": forward_path.name,
            "sha256": forward_sha,
            "Q": int(forward.num_qubits),
            "static_paid_toffolis": int(forward.operation_statistics().num_toffoli_like),
            "q_cap": 900,
            "fits_q_cap": int(forward.num_qubits) <= 900,
            "q_over_cap": max(0, int(forward.num_qubits) - 900),
            "mean_paid_toffolis_over_sample": dynamic_paid / len(values),
            "operations": len(forward),
        },
        "forward_then_inverse": {
            "kmb": roundtrip_path.name,
            "sha256": roundtrip_sha,
            "Q": int(roundtrip.num_qubits),
            "static_paid_toffolis": int(roundtrip.operation_statistics().num_toffoli_like),
            "mean_paid_toffolis_over_sample": roundtrip_paid / len(values),
            "operations": len(roundtrip),
        },
        "comparison_to_exp370": {
            "exp370_Q": 899,
            "exp370_static_paid_toffolis": 251,
            "delta_Q": int(forward.num_qubits) - 899,
            "delta_static_paid_toffolis": int(forward.operation_statistics().num_toffoli_like) - 251,
        },
        "decision": "The three-symbol partial interface includes C1,C2,L and a compact shift-1 encoding, with C3 and last discrepancy omitted. It fits the 900-qubit cap only as this partial interface; no full 70-symbol recurrence, D/H construction, invalid-D identity extension, or Top-1 solution is established.",
    }
    RECEIPT.write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(receipt, indent=2))


if __name__ == "__main__":
    main()
