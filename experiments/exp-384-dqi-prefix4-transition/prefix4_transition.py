"""Four-symbol BM prefix code and classical one-step state reconstruction check."""
from __future__ import annotations

import importlib.util
import itertools
import json
import random
from pathlib import Path

import numpy as np


ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parent
SOURCE = ROOT / "experiments/exp-381-dqi-inplace-prefix3-code/inplace_codec.py"

spec = importlib.util.spec_from_file_location("exp381_prefix3", SOURCE)
assert spec and spec.loader
exp381 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(exp381)
km = exp381.km
bm = exp381.bm
FIELD = exp381.FIELD


def prefix4_code(s0: int, s1: int, s2: int, s3: int, field=FIELD) -> tuple[int, int, int, int]:
    """Keep the exp-381 pair code and append S2 and S3 as raw residuals."""
    return s0, s1 if s0 == 0 else field.mul(s1, field.inv(s0)), s2, s3


def prefix4_decode(c0: int, ratio: int, s2: int, s3: int, field=FIELD) -> tuple[int, int, int, int]:
    s0, s1 = (0, ratio) if c0 == 0 else (c0, field.mul(ratio, c0))
    return s0, s1, s2, s3


def bm_step_from_state3(state3, previous: tuple[int, int, int], sample: int, field=FIELD):
    """Apply exactly one BM round using only state-after-S2 plus S0..S2 and S3."""
    c_coeff, backup_coeff, complexity, shift, last_discrepancy = state3
    c = [1, *c_coeff]
    backup = [1, *backup_coeff]
    c.extend([0] * (5 - len(c)))
    backup.extend([0] * (5 - len(backup)))

    discrepancy = sample
    for offset in range(1, complexity + 1):
        discrepancy ^= field.mul(c[offset], previous[3 - offset])

    if discrepancy == 0:
        shift += 1
    else:
        old_c = c.copy()
        factor = field.mul(discrepancy, field.inv(last_discrepancy))
        for offset in range(5 - shift):
            if backup[offset]:
                c[offset + shift] ^= field.mul(factor, backup[offset])

        if 2 * complexity <= 3:
            complexity = 4 - complexity
            backup = old_c
            last_discrepancy = discrepancy
            shift = 1
        else:
            shift += 1

    return bm._pack(c, backup, complexity, shift, last_discrepancy).key()


def state4_from_code(c0: int, ratio: int, s2: int, s3: int, field=FIELD):
    prefix = prefix4_decode(c0, ratio, s2, s3, field)
    state3 = exp381.prefix3_state_from_code(c0, ratio, s2, field=field)
    return bm_step_from_state3(state3, prefix[:3], prefix[3], field)


def metadata() -> str:
    lines = []
    for word in range(4):
        lines.append(f'REGISTER r{word} "S{word}"')
        lines.extend(f"APPEND_TO_REGISTER q{12 * word + bit} r{word}" for bit in range(12))
    return "\n".join(lines)


def build(roundtrip: bool, path: Path):
    builder = km.CircuitBuilder()
    words = [builder.alloc_qubits(12) for _ in range(4)]
    exp381.scale_pair_in_place(builder, words[0], words[1], decode=False)
    if roundtrip:
        exp381.scale_pair_in_place(builder, words[0], words[1], decode=True)
    circuit = km.Circuit(metadata()) + builder.finish_circuit()
    circuit.to_file(str(path), format="kmb")
    return circuit, words


def words_to_bits(words: np.ndarray) -> np.ndarray:
    return ((words[:, :, None] >> np.arange(12, dtype=np.uint16)) & 1).transpose(1, 2, 0).reshape(48, len(words)).astype(bool)


def bits_to_words(bits: np.ndarray) -> np.ndarray:
    grouped = bits.reshape(4, 12, bits.shape[1]).astype(np.uint16)
    values = (grouped * (np.uint16(1) << np.arange(12, dtype=np.uint16)[None, :, None])).sum(axis=1)
    return values.T


def simulator_check(circuit, words, values: np.ndarray):
    sim = km.Simulator(batch_size=len(values), seed=3842026, debug_print=False, counting_operations=True)
    sim.use_same_registers_as(circuit)
    data = km.array([q for word in words for q in word])
    sim.write_across_shots(data, words_to_bits(values))
    sim.do(circuit)
    actual = bits_to_words(sim.read_across_shots(data))
    scratch = sim.read_across_shots(km.array([km.q(q) for q in range(48, circuit.num_qubits)]))
    phase = sim.read_phase_flipped_across_shots()
    return actual, not np.any(scratch), phase, int(sim.operation_statistics().num_toffoli_like)


def main() -> None:
    small_field = bm.GF2Field(2, 0b111)
    small_prefixes = list(itertools.product(range(4), repeat=4))
    state_fibers: dict[tuple[object, ...], list[tuple[int, ...]]] = {}
    for prefix in small_prefixes:
        code = prefix4_code(*prefix, field=small_field)
        assert prefix4_decode(*code, field=small_field) == prefix
        state = state4_from_code(*code, field=small_field)
        reference = bm.bm_prefix_states(prefix, small_field)[-1].key()
        assert state == reference, (prefix, code, state4_from_code(*code, field=small_field), reference)
        state_fibers.setdefault(state, []).append(prefix)

    rng = random.Random(3842026)
    gf12_prefixes = [
        (0, 0, 0, 0), (0, 0, 0, 1), (0, 0, 1, 0), (0, 1, 0, 0),
        (1, 0, 0, 0), (1, 1, 0, 1), (4095, 0, 0, 1), (4095, 4095, 4095, 4095),
    ]
    gf12_prefixes.extend(tuple(rng.randrange(FIELD.order) for _ in range(4)) for _ in range(56))
    for prefix in gf12_prefixes:
        code = prefix4_code(*prefix)
        assert prefix4_decode(*code) == prefix
        assert state4_from_code(*code) == bm.bm_prefix_states(prefix, FIELD)[-1].key()

    values = np.asarray(gf12_prefixes, dtype=np.uint16)
    expected = np.asarray([prefix4_code(*(int(x) for x in row)) for row in values], dtype=np.uint16)
    encode_path = OUT / "prefix4_inplace_encode.kmb"
    encode, words = build(False, encode_path)
    encoded, clean_encode, phase_encode, dynamic_paid = simulator_check(encode, words, values)
    assert np.array_equal(encoded, expected)
    assert clean_encode and not np.any(phase_encode)

    roundtrip_path = OUT / "prefix4_inplace_roundtrip.kmb"
    roundtrip, words2 = build(True, roundtrip_path)
    restored, clean_roundtrip, phase_roundtrip, roundtrip_paid = simulator_check(roundtrip, words2, values)
    assert np.array_equal(restored, values)
    assert clean_roundtrip and not np.any(phase_roundtrip)

    receipt = {
        "experiment": "exp-384-dqi-prefix4-transition",
        "status": "PASS_PREFIX4_CODE_AND_CLASSICAL_STATE_TRANSITION",
        "scope": "Exact reversible 48-bit four-symbol prefix code and exact classical BM transition from state-after-S2 plus S3; no compiled BM-state decoder or DQI recurrence.",
        "gf2_2_prefix4_exhaustive_cases": len(small_prefixes),
        "gf2_2_distinct_full_states": len(state_fibers),
        "gf2_2_collision_fibers": sum(len(values) > 1 for values in state_fibers.values()),
        "gf2_12_deterministic_cases": len(gf12_prefixes),
        "gf2_12_seed": 3842026,
        "state4_from_code_matches_bm_reference": True,
        "code_inverse_restores_four_symbols": True,
        "information_bound": {
            "input_prefix_bits": 48,
            "prefix_code_bits": 48,
            "compression_bits": 0,
            "full_dqi_bank_plus_encode_scratch_qubits": 840 + int(encode.num_qubits) - 48,
            "full_dqi_bank_plus_roundtrip_scratch_qubits": 840 + int(roundtrip.num_qubits) - 48,
        },
        "native_prefix_codec": {
            "code": "(S0,S1/S0,S2,S3) for S0!=0; (0,S1,S2,S3) for S0=0",
            "forward": {
                "Q": int(encode.num_qubits),
                "static_paid_toffolis": int(encode.operation_statistics().num_toffoli_like),
                "mean_paid_toffolis_over_sample": dynamic_paid / len(values),
                "scratch_clean": clean_encode,
                "phase_flips": int(np.count_nonzero(phase_encode)),
                "kmb": encode_path.name,
            },
            "encode_then_decode": {
                "Q": int(roundtrip.num_qubits),
                "static_paid_toffolis": int(roundtrip.operation_statistics().num_toffoli_like),
                "mean_paid_toffolis_over_sample": roundtrip_paid / len(values),
                "scratch_clean": clean_roundtrip,
                "phase_flips": int(np.count_nonzero(phase_roundtrip)),
                "kmb": roundtrip_path.name,
            },
        },
        "decision": "The reversible code and state-after-S2 plus S3 classical transition are exact on all GF(4) four-symbol prefixes and 64 deterministic GF(2^12) prefixes. It retains all 48 prefix bits and does not compile the BM state transition; its Q=86 local codec would use 878 qubits beside the live 840-qubit syndrome bank, leaving 22 qubits before other workspace.",
    }
    serialized = json.dumps(receipt, indent=2) + "\n"
    (OUT / "eval_receipt.json").write_text(serialized, encoding="utf-8")
    (ROOT / "evals/2026-12-31-exp384-dqi-prefix4-transition.json").write_text(
        serialized, encoding="utf-8"
    )
    print(json.dumps(receipt, indent=2))


if __name__ == "__main__":
    main()
