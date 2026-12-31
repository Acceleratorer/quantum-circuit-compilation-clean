"""State-injectivity screen plus a native two-symbol in-place BM code."""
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
RECEIPT = ROOT / "evals/2026-12-31-exp379-dqi-inplace-prefix-code.json"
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


def pair_code(s0: int, s1: int) -> tuple[int, int]:
    """Encode the full two-symbol BM state in 24 bits, no residual required."""
    return s0, s1 if s0 == 0 else FIELD.mul(s1, FIELD.inv(s0))


def pair_decode(code0: int, code1: int) -> tuple[int, int]:
    return (0, code1) if code0 == 0 else (code0, FIELD.mul(code1, code0))


def pair_state_from_code(code0: int, code1: int):
    if code0 == 0 and code1 == 0:
        return (), (), 0, 3, 1
    if code0 == 0:
        return (0, code1), (), 2, 1, code1
    return ((code1,) if code1 else ()), (), 1, 2, code0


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
    for word in range(4):
        lines.append(f'REGISTER r{word} "S{word}"')
        lines.extend(f"APPEND_TO_REGISTER q{12 * word + bit} r{word}" for bit in range(12))
    return "\n".join(lines)


def build(roundtrip: bool, target: Path):
    builder = km.CircuitBuilder()
    words = [builder.alloc_qubits(12) for _ in range(4)]
    scale_pair_in_place(builder, words[0], words[1], decode=False)
    if roundtrip:
        scale_pair_in_place(builder, words[0], words[1], decode=True)
    circuit = km.Circuit(metadata()) + builder.finish_circuit()
    circuit.to_file(str(target), format="kmb")
    with target.open("rb") as source:
        digest = hashlib.file_digest(source, "sha256").hexdigest()
    return circuit, words, digest


def words_to_bits(words: np.ndarray) -> np.ndarray:
    return ((words[:, :, None] >> np.arange(12, dtype=np.uint16)) & 1).transpose(1, 2, 0).reshape(48, len(words)).astype(bool)


def bits_to_words(bits: np.ndarray) -> np.ndarray:
    grouped = bits.reshape(4, 12, bits.shape[1]).astype(np.uint16)
    values = (grouped * (np.uint16(1) << np.arange(12, dtype=np.uint16)[None, :, None])).sum(axis=1)
    return values.T


def simulator_check(circuit, words, values: np.ndarray):
    sim = km.Simulator(batch_size=len(values), seed=3792026, debug_print=False, counting_operations=True)
    sim.use_same_registers_as(circuit)
    all_qubits = km.array([q for word in words for q in word])
    sim.write_across_shots(all_qubits, words_to_bits(values))
    sim.do(circuit)
    actual = bits_to_words(sim.read_across_shots(all_qubits))
    scratch = sim.read_across_shots(km.array([km.q(q) for q in range(48, circuit.num_qubits)]))
    phase = sim.read_phase_flipped_across_shots()
    paid = int(sim.operation_statistics().num_toffoli_like)
    return actual, not np.any(scratch), phase, paid


def injectivity_screen(sequences, field) -> dict[str, object]:
    fibers: dict[tuple[object, ...], list[tuple[int, ...]]] = {}
    for sequence in sequences:
        key = bm.bm_prefix_states(sequence, field)[-1].key()
        fibers.setdefault(key, []).append(tuple(sequence))
    collisions = [values for values in fibers.values() if len(values) > 1]
    return {
        "prefixes": len(sequences),
        "unique_full_states": len(fibers),
        "collision_fibers": len(collisions),
        "max_fiber_size": max(map(len, fibers.values()), default=0),
        "sample_collision": collisions[0][:2] if collisions else None,
    }


def main() -> None:
    small_field = bm.GF2Field(2, 0b111)
    small_sequences = list(itertools.product(range(4), repeat=4))
    small_screen = injectivity_screen(small_sequences, small_field)

    rng = random.Random(3792026)
    gf12_prefixes = [
        (0, 0, 0, 0), (0, 0, 0, 1), (0, 0, 1, 0), (0, 1, 0, 0),
        (1, 0, 0, 0), (1, 1, 0, 1), (4095, 0, 0, 1), (4095, 4095, 4095, 4095),
    ]
    gf12_prefixes.extend(tuple(rng.randrange(FIELD.order) for _ in range(4)) for _ in range(248))
    gf12_screen = injectivity_screen(gf12_prefixes, FIELD)
    projection_a = bm.bm_prefix_states((1, 0, 1, 1), FIELD)[-1]
    projection_b = bm.bm_prefix_states((1, 1, 0, 1), FIELD)[-1]
    projection_collision = (
        projection_a.c_coefficients == projection_b.c_coefficients
        and projection_a.linear_complexity == projection_b.linear_complexity
        and projection_a.shift == projection_b.shift
        and projection_a.last_discrepancy == projection_b.last_discrepancy
        and projection_a.backup_coefficients != projection_b.backup_coefficients
    )
    assert projection_collision

    pair_prefixes = [(0, 0), (0, 1), (1, 0), (1, 1), (0, 4095), (4095, 0)]
    pair_prefixes.extend((rng.randrange(FIELD.order), rng.randrange(FIELD.order)) for _ in range(58))
    for pair in itertools.product(range(4), repeat=2):
        assert pair_decode(*pair_code(*pair)) == pair
    assert all(pair_decode(*pair_code(*pair)) == pair for pair in pair_prefixes)
    for pair in pair_prefixes:
        expected_state = bm.bm_prefix_states(pair, FIELD)[-1].key()
        assert pair_state_from_code(*pair_code(*pair)) == expected_state

    values = np.array([(*pair, rng.randrange(4096), rng.randrange(4096)) for pair in pair_prefixes], dtype=np.uint16)
    expected_encoded = np.array([(*pair_code(int(row[0]), int(row[1])), int(row[2]), int(row[3])) for row in values], dtype=np.uint16)

    forward_path = OUT / "prefix2_inplace_encode.kmb"
    forward, words, forward_sha = build(False, forward_path)
    encoded, scratch_clean, phase, dynamic_paid = simulator_check(forward, words, values)
    assert np.array_equal(encoded, expected_encoded)
    assert scratch_clean and not np.any(phase)

    roundtrip_path = OUT / "prefix2_inplace_roundtrip.kmb"
    roundtrip, words2, roundtrip_sha = build(True, roundtrip_path)
    restored, scratch_clean2, phase2, roundtrip_paid = simulator_check(roundtrip, words2, values)
    assert np.array_equal(restored, values)
    assert scratch_clean2 and not np.any(phase2)

    receipt = {
        "experiment": "exp-379",
        "status": "PROMISING_INJECTIVE_SAMPLES_AND_PAIR_CODEC_PASS",
        "scope": "four-symbol full-state injectivity screen plus an exact native two-symbol in-place code; no four-symbol state transform",
        "state_injectivity": {
            "GF4_exhaustive_length4": small_screen,
            "GF2_12_deterministic_length4": gf12_screen,
            "GF2_12_seed": 3792026,
            "structural_note": "the full four-symbol state is injective in the exhaustively tested GF(4) image and sampled GF(2^12) prefixes; no full-field proof is claimed",
            "projection_collision_without_B1": {
                "prefix_a": [1, 0, 1, 1],
                "prefix_b": [1, 1, 0, 1],
                "same_C_L_shift_last": True,
                "different_B": [list(projection_a.backup_coefficients), list(projection_b.backup_coefficients)],
            },
        },
        "information_bound": {
            "input_prefix_bits": 48,
            "minimum_reversible_code_bits": 48,
            "residual_bits_for_injective_state_map": 0,
            "interpretation": "a same-width dense code is information-theoretically possible if full-state injectivity holds; fewer than 48 bits cannot preserve every 4-word prefix",
        },
        "native_pair_codec": {
            "code": "(S0, S1/S0) when S0!=0; (0,S1) when S0=0",
            "residual": "S2,S3 remain unchanged, so the four-word prefix is fully restorable",
            "pair_injective_reason": "the multiplier is 1 for S0=0 and inv(S0) otherwise, hence always nonzero; the inverse multiplier is 1 or S0 respectively",
            "deterministic_pairs": len(pair_prefixes),
            "GF4_pairs_exhaustive": 16,
            "encoded_pair_matches_classical_code": True,
            "code_determines_full_two_symbol_BM_state": True,
            "decode_restores_all_four_words": True,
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
        "decision": "A 24-bit in-place prefix2 BM code plus raw S2,S3 residual is natively reversible and restores the four input words. Full four-symbol BM-state compression into 48 bits remains unproven; injectivity samples alone are not a full-field proof.",
    }
    RECEIPT.write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(receipt, indent=2))


if __name__ == "__main__":
    main()
