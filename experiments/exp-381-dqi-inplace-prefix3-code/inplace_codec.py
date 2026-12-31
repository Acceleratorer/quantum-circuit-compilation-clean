"""Native three-symbol BM prefix code: encoded pair plus raw S2 residual."""
from __future__ import annotations

import hashlib
import importlib.util
import itertools
import json
import random
import sys
from pathlib import Path

import numpy as np


ROOT = Path(__file__).resolve().parents[2]
ARITHMETIC = ROOT / "src/dqi/pro_q2_897/exp/arithmetic"
BM_MODEL = ROOT / "experiments/exp-045/bm_state_model.py"
RECEIPT = ROOT / "evals/2026-12-31-exp381-dqi-inplace-prefix3-code.json"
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


def prefix3_code(s0: int, s1: int, s2: int, field=FIELD) -> tuple[int, int, int]:
    """Encode the pair BM state plus a raw S2 residual in 36 bits."""
    return s0, s1 if s0 == 0 else field.mul(s1, field.inv(s0)), s2


def prefix3_decode(code0: int, code1: int, code2: int, field=FIELD) -> tuple[int, int, int]:
    """Invert prefix3_code exactly."""
    s0, s1 = (0, code1) if code0 == 0 else (code0, field.mul(code1, code0))
    return s0, s1, code2


def prefix3_state_from_code(code0: int, ratio: int, s2: int, field=FIELD):
    """Reconstruct the complete three-symbol BM state from the 36-bit code."""
    if code0 == 0:
        if ratio == 0:
            return ((0, 0, s2), (), 3, 1, s2) if s2 else ((), (), 0, 4, 1)
        return (field.mul(s2, field.inv(ratio)), ratio), (), 2, 2, ratio

    discrepancy = s2 ^ field.mul(code0, field.mul(ratio, ratio))
    if discrepancy == 0:
        return ((ratio,) if ratio else ()), (), 1, 3, code0
    coefficients = (ratio, field.mul(discrepancy, field.inv(code0)))
    while coefficients and not coefficients[-1]:
        coefficients = coefficients[:-1]
    backup = (ratio,) if ratio else ()
    return coefficients, backup, 2, 1, discrepancy


def scale_pair_in_place(builder, s0, s1, decode: bool) -> None:
    """Apply y*=inv(x) when x!=0, else y unchanged; or its inverse."""
    z0 = builder.alloc_qubits(1)[0]
    zero_xor(builder, s0, z0)
    inverse_s0 = ar.inverse(builder, s0)

    # f=inv(S0)+[S0=0], f^-1=S0+[S0=0].
    builder.cx(z0, inverse_s0[0])
    inverse_factor = builder.alloc_qubits(12)
    for i in range(12):
        builder.cx(s0[i], inverse_factor[i])
    builder.cx(z0, inverse_factor[0])
    product = builder.alloc_qubits(12)

    if decode:
        ar.mul_xor(builder, s1, inverse_factor, product)
        builder.swap(s1, product)
        ar.mul_xor(builder, s1, inverse_s0, product)
    else:
        ar.mul_xor(builder, s1, inverse_s0, product)
        builder.swap(s1, product)
        ar.mul_xor(builder, s1, inverse_factor, product)

    builder.free(product)
    for i in range(12):
        builder.cx(s0[i], inverse_factor[i])
    builder.cx(z0, inverse_factor[0])
    builder.free(inverse_factor)
    builder.cx(z0, inverse_s0[0])
    ar.erase_inverse(builder, s0, inverse_s0)
    builder.free(inverse_s0)
    zero_xor(builder, s0, z0)
    builder.free(z0)


def metadata() -> str:
    lines: list[str] = []
    for word in range(3):
        lines.append(f'REGISTER r{word} "S{word}"')
        lines.extend(f"APPEND_TO_REGISTER q{12 * word + bit} r{word}" for bit in range(12))
    return "\n".join(lines)


def build(roundtrip: bool, target: Path):
    builder = km.CircuitBuilder()
    words = [builder.alloc_qubits(12) for _ in range(3)]
    scale_pair_in_place(builder, words[0], words[1], decode=False)
    if roundtrip:
        scale_pair_in_place(builder, words[0], words[1], decode=True)
    circuit = km.Circuit(metadata()) + builder.finish_circuit()
    circuit.to_file(str(target), format="kmb")
    with target.open("rb") as source:
        digest = hashlib.file_digest(source, "sha256").hexdigest()
    return circuit, words, digest


def words_to_bits(words: np.ndarray) -> np.ndarray:
    return ((words[:, :, None] >> np.arange(12, dtype=np.uint16)) & 1).transpose(1, 2, 0).reshape(36, len(words)).astype(bool)


def bits_to_words(bits: np.ndarray) -> np.ndarray:
    grouped = bits.reshape(3, 12, bits.shape[1]).astype(np.uint16)
    values = (grouped * (np.uint16(1) << np.arange(12, dtype=np.uint16)[None, :, None])).sum(axis=1)
    return values.T


def simulator_check(circuit, words, values: np.ndarray):
    sim = km.Simulator(batch_size=len(values), seed=3792026, debug_print=False, counting_operations=True)
    sim.use_same_registers_as(circuit)
    all_qubits = km.array([q for word in words for q in word])
    sim.write_across_shots(all_qubits, words_to_bits(values))
    sim.do(circuit)
    actual = bits_to_words(sim.read_across_shots(all_qubits))
    scratch = sim.read_across_shots(km.array([km.q(q) for q in range(36, circuit.num_qubits)]))
    phase = sim.read_phase_flipped_across_shots()
    paid = int(sim.operation_statistics().num_toffoli_like)
    return actual, not np.any(scratch), phase, paid


def main() -> None:
    small_field = bm.GF2Field(2, 0b111)
    small_prefixes = list(itertools.product(range(4), repeat=3))

    rng = random.Random(3812026)
    gf12_prefixes = [
        (0, 0, 0), (0, 0, 1), (0, 1, 0), (0, 1, 1),
        (1, 0, 0), (1, 1, 0), (4095, 0, 0), (4095, 4095, 4095),
    ]
    gf12_prefixes.extend(tuple(rng.randrange(FIELD.order) for _ in range(3)) for _ in range(56))
    for prefix in small_prefixes:
        code = prefix3_code(*prefix, field=small_field)
        assert prefix3_decode(*code, field=small_field) == prefix
        expected_state = bm.bm_prefix_states(prefix, small_field)[-1].key()
        assert prefix3_state_from_code(*code, field=small_field) == expected_state
    for prefix in gf12_prefixes:
        assert prefix3_decode(*prefix3_code(*prefix)) == prefix
        code = prefix3_code(*prefix)
        expected_state = bm.bm_prefix_states(prefix, FIELD)[-1].key()
        assert prefix3_state_from_code(*code) == expected_state

    values = np.array(gf12_prefixes, dtype=np.uint16)
    expected_encoded = np.array([prefix3_code(*(int(x) for x in row)) for row in values], dtype=np.uint16)

    forward_path = OUT / "prefix3_inplace_encode.kmb"
    forward, words, forward_sha = build(False, forward_path)
    encoded, scratch_clean, phase, dynamic_paid = simulator_check(forward, words, values)
    assert np.array_equal(encoded, expected_encoded)
    assert scratch_clean and not np.any(phase)

    roundtrip_path = OUT / "prefix3_inplace_roundtrip.kmb"
    roundtrip, words2, roundtrip_sha = build(True, roundtrip_path)
    restored, scratch_clean2, phase2, roundtrip_paid = simulator_check(roundtrip, words2, values)
    assert np.array_equal(restored, values)
    assert scratch_clean2 and not np.any(phase2)

    receipt = {
        "experiment": "exp-381",
        "status": "PASS_PREFIX3_PAIR_CODE_PLUS_RAW_S2",
        "scope": "exact 36-bit reversible code and complete three-symbol BM state reconstruction; no claim about longer prefixes or streaming transitions",
        "information_bound": {
            "input_prefix_bits": 36,
            "minimum_reversible_code_bits": 36,
            "residual_bits": 12,
            "interpretation": "the pair BM code uses 24 bits and raw S2 supplies the remaining 12 bits; the transform is exactly reversible",
        },
        "gf2_2_prefix3_exhaustive_cases": len(small_prefixes),
        "gf2_12_deterministic_cases": len(gf12_prefixes),
        "gf2_2_model_checks_only": True,
        "gf2_12_seed": 3812026,
        "encoded_prefix_matches_classical_code": True,
        "code_determines_complete_three_symbol_bm_state": True,
        "decode_restores_all_three_words": True,
        "native_prefix3_codec": {
            "code": "(S0, S1/S0, S2) when S0!=0; (0,S1,S2) when S0=0",
            "inverse": "(C0, C1*C0, C2) when C0!=0; (0,C1,C2) when C0=0",
            "state_decoder": "branch on C0 and C1; for C0!=0 use discrepancy d=C2+C0*C1^2, with backup coefficients equal to trimmed (C1,) when d!=0",
            "scratch_clean_forward": scratch_clean,
            "scratch_clean_roundtrip": scratch_clean2,
            "phase_flips_forward": int(np.count_nonzero(phase)),
            "phase_flips_roundtrip": int(np.count_nonzero(phase2)),
            "forward": {
                "kmb": forward_path.name,
                "sha256": forward_sha,
                "Q": int(forward.num_qubits),
                "static_paid_toffolis": int(forward.operation_statistics().num_toffoli_like),
                "mean_paid_toffolis_over_sample": dynamic_paid / len(values),
                "operations": len(forward),
            },
            "encode_then_decode": {
                "kmb": roundtrip_path.name,
                "sha256": roundtrip_sha,
                "Q": int(roundtrip.num_qubits),
                "static_paid_toffolis": int(roundtrip.operation_statistics().num_toffoli_like),
                "mean_paid_toffolis_over_sample": roundtrip_paid / len(values),
                "operations": len(roundtrip),
            },
        },
        "decision": "The first three GF(2^12) symbols have an exact 36-bit reversible encoding; the encoded values reconstruct the complete BM state after S2. This does not establish a compact four-symbol code or future-state sufficiency.",
    }
    RECEIPT.write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(receipt, indent=2))


if __name__ == "__main__":
    main()
