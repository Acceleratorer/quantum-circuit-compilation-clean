"""Native two-symbol reversible BM prefix block on the 70-word DQI bank.

This is a prefix extraction primitive, not a complete syndrome-to-(D,H)
decoder. It leaves the 70 syndrome words intact and XORs the packed BM state
after two symbols into 40 clean output qubits.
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
RECEIPT = ROOT / "evals/2026-12-31-exp367-dqi-prefix-prototype.json"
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


def prefix2_xor(builder, syndrome, c1, c2, linear_complexity, shift, last_discrepancy) -> None:
    """XOR the packed standard-BM state after S0,S1 into the output words.

    Packed output is (C1, C2, L[1:0], shift[1:0], last_discrepancy).
    The BM backup polynomial is the fixed constant 1 for this two-symbol
    prefix and therefore needs no output word.
    """
    s0, s1 = syndrome[:12], syndrome[12:24]

    # After two symbols, C1 = S1/S0 when S0 is nonzero. The field
    # inverse helper maps zero to zero, which also handles the S0=0 branch.
    inverse_s0 = ar.inverse(builder, s0)
    ar.mul_xor(builder, s1, inverse_s0, c1)
    ar.erase_inverse(builder, s0, inverse_s0)
    builder.free(inverse_s0)

    z0 = builder.alloc_qubits(1)[0]
    zd = builder.alloc_qubits(1)[0]
    zero_xor(builder, s0, z0)
    zero_xor(builder, s1, zd)

    # C2 = S1 only in the S0=0 branch; last discrepancy is S0, S1,
    # or the initial 1 for the all-zero two-symbol sequence.
    for i in range(12):
        builder.ccx(z0, s1[i], c2[i])
        builder.cx(s0[i], last_discrepancy[i])
        builder.ccx(z0, s1[i], last_discrepancy[i])
    builder.ccx(z0, zd, last_discrepancy[0])

    # L=0,1,2 and m=3,2,1 on the (S0=0,S1=0), (S0!=0),
    # and (S0=0,S1!=0) branches, respectively.
    builder.x(linear_complexity[0])
    builder.cx(z0, linear_complexity[0])
    builder.x(zd)
    builder.ccx(z0, zd, linear_complexity[1])
    builder.x(zd)
    builder.cx(z0, shift[0])
    builder.x(shift[1])
    builder.cx(z0, shift[1])
    builder.ccx(z0, zd, shift[1])

    zero_xor(builder, s1, zd)
    zero_xor(builder, s0, z0)
    builder.free([z0, zd])


def metadata(syndrome, outputs) -> str:
    lines: list[str] = []
    for i in range(70):
        lines.append(f'REGISTER r{i} "S{i}"')
        lines.extend(f"APPEND_TO_REGISTER q{12 * i + j} r{i}" for j in range(12))
    q = 840
    for index, (name, width) in enumerate(
        zip(("C1", "C2", "L", "shift", "last_discrepancy"), (12, 12, 2, 2, 12))
    ):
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
    last_discrepancy = builder.alloc_qubits(12)
    outputs = [c1, c2, linear_complexity, shift, last_discrepancy]
    prefix2_xor(builder, syndrome, *outputs)
    if roundtrip:
        prefix2_xor(builder, syndrome, *outputs)
    circuit = km.Circuit(metadata(syndrome, outputs)) + builder.finish_circuit()
    circuit.to_file(str(target), format="kmb")
    digest = hashlib.file_digest(target.open("rb"), "sha256").hexdigest()
    return circuit, syndrome, outputs, digest


def words_to_bits(words: np.ndarray) -> np.ndarray:
    return ((words[:, :, None] >> np.arange(12, dtype=np.uint16)) & 1).transpose(1, 2, 0).reshape(840, len(words)).astype(bool)


def state_bits(state) -> list[bool]:
    c = list(state.c_coefficients) + [0, 0]
    return (
        [bool((c[0] >> i) & 1) for i in range(12)]
        + [bool((c[1] >> i) & 1) for i in range(12)]
        + [bool((state.linear_complexity >> i) & 1) for i in range(2)]
        + [bool((state.shift >> i) & 1) for i in range(2)]
        + [bool((state.last_discrepancy >> i) & 1) for i in range(12)]
    )


def read_words(sim, qubits, widths: tuple[int, ...]) -> list[np.ndarray]:
    bits = sim.read_across_shots(km.array(qubits)).astype(np.uint64)
    out: list[np.ndarray] = []
    offset = 0
    for width in widths:
        values = (bits[offset : offset + width] * (np.uint64(1) << np.arange(width, dtype=np.uint64)[:, None])).sum(axis=0)
        out.append(values)
        offset += width
    return out


def simulator_check(circuit, syndrome, outputs, values: np.ndarray):
    sim = km.Simulator(batch_size=len(values), seed=3672026, debug_print=False, counting_operations=True)
    sim.use_same_registers_as(circuit)
    all_qubits = km.array(list(syndrome) + [q for reg in outputs for q in reg])
    input_bits = words_to_bits(values)
    output_bits = np.zeros((40, len(values)), dtype=bool)
    sim.write_across_shots(all_qubits, np.vstack((input_bits, output_bits)))
    sim.do(circuit)
    output = sim.read_across_shots(km.array([q for reg in outputs for q in reg]))
    phases = sim.read_phase_flipped_across_shots()
    restored = sim.read_across_shots(km.array(list(syndrome)))
    paid = int(sim.operation_statistics().num_toffoli_like)
    return output, restored, phases, paid


def main() -> None:
    rng = random.Random(3672026)
    cases = [(0, 0), (0, 1), (1, 0), (1, 1), (0x0234, 4095), (4095, 0x0234)]
    cases.extend((rng.randrange(4096), rng.randrange(4096)) for _ in range(58))
    values = np.array([[a, b, *[rng.randrange(4096) for _ in range(68)]] for a, b in cases], dtype=np.uint16)

    forward_path = OUT / "prefix2_forward.kmb"
    forward, syndrome, outputs, forward_sha = build(False, forward_path)
    out, restored, phase, dynamic_paid = simulator_check(forward, syndrome, outputs, values)
    expected = np.stack([state_bits(bm.bm_prefix_states([int(row[0]), int(row[1])], FIELD)[-1]) for row in values], axis=1)
    if not np.array_equal(out, expected):
        mismatches = np.flatnonzero(np.any(out != expected, axis=0))[:8]
        print("prefix mismatches", [(int(i), out[:, i].astype(int).tolist(), expected[:, i].astype(int).tolist()) for i in mismatches])
        raise AssertionError("native BM prefix state differs from classical reference")
    assert np.array_equal(restored, words_to_bits(values))
    assert not np.any(phase), int(np.count_nonzero(phase))

    roundtrip_path = OUT / "prefix2_roundtrip.kmb"
    roundtrip, syndrome2, outputs2, roundtrip_sha = build(True, roundtrip_path)
    out2, restored2, phase2, roundtrip_paid = simulator_check(roundtrip, syndrome2, outputs2, values)
    assert not np.any(out2)
    assert np.array_equal(restored2, words_to_bits(values))
    assert not np.any(phase2), int(np.count_nonzero(phase2))

    receipt = {
        "experiment": "exp-367",
        "status": "PASS_TWO_SYMBOL_PREFIX_ONLY",
        "scope": "native reversible extraction of the standard BM packed state after S0,S1; no complete S->(D,H) decoder",
        "source_pins": {
            "pr246": "f88814465d71ec05d9585efb78a7da1aca560e8d",
            "pr247": "945c1a3ea8f34d0fb007dce04833a5a296842590",
            "local_dqi_kit_hash": "b3354f60e459dcebe67910363e96498f8bb0aa7f699bc016ef962015c3732fd6",
        },
        "prefix_input": "70 GF(2^12) syndrome words; only S0,S1 feed the two-symbol block",
        "packed_state": ["C1", "C2", "L[1:0]", "shift[1:0]", "last_discrepancy"],
        "backup_polynomial": "constant 1; nonconstant backup coefficients are zero after two symbols",
        "classical_reference": "experiments/exp-045/bm_state_model.py",
        "synthesis_gate_status": {
            "native_kmb_build": "PASS",
            "bm_prefix_semantics": "PASS_64_CASES",
            "forward_inverse_cleanup_and_phase": "PASS",
            "q_cap_900": "FAIL_11_OVER",
        },
        "native_checks": {
            "cases": len(values),
            "verification_command": "..\\..\\.venv\\Scripts\\python.exe experiments/exp-367-dqi-prefix-prototype/prototype.py",
            "prefix_state_matches_bm_reference": True,
            "syndrome_words_restored_forward": True,
            "roundtrip_outputs_clean": True,
            "roundtrip_syndrome_words_restored": True,
            "phase_flips_forward": int(np.count_nonzero(phase)),
            "phase_flips_roundtrip": int(np.count_nonzero(phase2)),
            "invalid_D_behavior": "not applicable: no D locator or H frame is constructed by a two-symbol prefix",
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
        "decision": "The first two-symbol BM prefix has an exact native, phase-clean reversible extraction on the 70-word register bank, but retaining the syndrome plus 40 output bits and inverse workspace is only a component interface. It does not establish a 70-symbol packed-state recurrence, D construction, H construction, invalid-D identity extension, or Top-1 gate fit.",
    }
    RECEIPT.write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(receipt, indent=2))


if __name__ == "__main__":
    main()
