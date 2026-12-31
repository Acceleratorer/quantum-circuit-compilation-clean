"""Native XOR oracle for the complete four-symbol Berlekamp–Massey state.

The current layout keeps the 48-bit prefix and writes the 78-bit state to a
separate target. It is a correctness and resource baseline, not the desired
Q=78 in-place encoder.
"""
from __future__ import annotations

import importlib.util
import itertools
import json
import random
import sys
from pathlib import Path

import numpy as np


ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parent
ARITHMETIC = ROOT / "src/dqi/pro_q2_897/exp/arithmetic"
BM_MODEL = ROOT / "experiments/exp-045/bm_state_model.py"
RECEIPT = OUT / "result.json"
sys.path.insert(0, str(ARITHMETIC))
import kickmix as km

sys.modules["circ"] = km
import field as ar

spec = importlib.util.spec_from_file_location("exp045_bm_state_model", BM_MODEL)
assert spec and spec.loader
bm = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = bm
spec.loader.exec_module(bm)
FIELD = bm.GF2Field(12, 0x1053)


def zero_xor(builder, word, target) -> None:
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
            builder.ccx(word[0], word[1], ladder[0])
    builder.x(word)
    builder.free(ladder)


def and_xor(builder, controls, values, target) -> None:
    """XOR a conjunction of literal controls into target, then clean ladder."""
    for qubit, value in zip(controls, values):
        if not value:
            builder.x(qubit)
    if len(controls) == 1:
        builder.cx(controls[0], target)
    elif len(controls) == 2:
        builder.ccx(controls[0], controls[1], target)
    else:
        ladder = builder.alloc_qubits(len(controls) - 2)
        builder.ccx(controls[0], controls[1], ladder[0])
        for index in range(2, len(controls) - 1):
            builder.ccx(ladder[index - 2], controls[index], ladder[index - 1])
        builder.ccx(ladder[-1], controls[-1], target)
        for index in reversed(range(2, len(controls) - 1)):
            builder.ccx(ladder[index - 2], controls[index], ladder[index - 1])
        builder.ccx(controls[0], controls[1], ladder[0])
        builder.free(ladder)
    for qubit, value in zip(controls, values):
        if not value:
            builder.x(qubit)


def xor_word(builder, source, target) -> None:
    for src, dst in zip(source, target):
        builder.cx(src, dst)


def controlled_word_xor(builder, control, source, target) -> None:
    for src, dst in zip(source, target):
        builder.ccx(control, src, dst)


class TempArena:
    def __init__(self, builder):
        self.builder = builder
        self.words = []
        self.cleanups = []

    def word(self):
        value = self.builder.alloc_qubits(12)
        self.words.append(value)
        return value

    def inverse(self, source):
        value = ar.inverse(self.builder, source)
        self.cleanups.append(("inverse", source, value))
        return value

    def mul(self, left, right):
        value = self.word()
        ar.mul_xor(self.builder, left, right, value)
        self.cleanups.append(("mul", left, right, value))
        return value

    def copy(self, source):
        value = self.word()
        xor_word(self.builder, source, value)
        self.cleanups.append(("xor", source, value))
        return value

    def square(self, source):
        value = self.word()
        ar.linear_xor(self.builder, source, value, ar.square_columns(12))
        self.cleanups.append(("square", source, value))
        return value

    def zero_flag(self, source):
        value = self.builder.alloc_qubits(1)[0]
        zero_xor(self.builder, source, value)
        self.cleanups.append(("zero", source, value))
        return value

    def and_flag(self, controls, values):
        value = self.builder.alloc_qubits(1)[0]
        and_xor(self.builder, controls, values, value)
        self.cleanups.append(("and", controls, values, value))
        return value

    def cleanup(self):
        for item in reversed(self.cleanups):
            if item[0] == "mul":
                _, left, right, value = item
                ar.mul_xor(self.builder, left, right, value)
            elif item[0] in ("xor", "square"):
                _, source, value = item
                if item[0] == "xor":
                    xor_word(self.builder, source, value)
                else:
                    ar.linear_xor(self.builder, source, value, ar.square_columns(12))
            elif item[0] == "zero":
                _, source, value = item
                zero_xor(self.builder, source, value)
            elif item[0] == "and":
                _, controls, values, value = item
                and_xor(self.builder, controls, values, value)
            elif item[0] == "inverse":
                _, source, value = item
                ar.erase_inverse(self.builder, source, value)
                self.builder.free(value)
        for value in reversed(self.words):
            self.builder.free(value)


BRANCHES = (
    ("L0_shift5", 0, 5),
    ("L4_shift1", 4, 1),
    ("L3_shift2", 3, 2),
    ("L2_shift3", 2, 3),
    ("L1_shift4", 1, 4),
    ("L3_shift1", 3, 1),
    ("L2_shift2", 2, 2),
)


def _branch_outputs(builder, inputs, outputs, branches, arena):
    s0, s1, s2, s3 = inputs
    c1, c2, c3, c4, r, last, linear, shift = outputs

    # Shared values for the S0 != 0 half of the partition.
    inv0 = arena.inverse(s0)
    r0 = arena.mul(s1, inv0)
    d2 = arena.copy(s2)
    ar.mul_xor(builder, r0, s1, d2)
    arena.cleanups.append(("mul", r0, s1, d2))

    inv1 = arena.inverse(s1)
    inv2 = arena.inverse(s2)
    invd2 = arena.inverse(d2)
    p3a = arena.mul(r0, s2)
    d3a = arena.copy(s3)
    ar.mul_xor(builder, r0, s2, d3a)
    arena.cleanups.append(("mul", r0, s2, d3a))
    q = arena.mul(d2, inv0)
    p3b = arena.mul(q, s1)
    d3b = arena.copy(d3a)
    xor_word(builder, p3b, d3b)
    arena.cleanups.append(("xor", p3b, d3b))

    c1s = arena.mul(s2, inv1)
    s1sq = arena.square(s1)
    ps = arena.mul(c1s, s2)
    d3s = arena.copy(s3)
    xor_word(builder, ps, d3s)
    xor_word(builder, s1sq, d3s)
    arena.cleanups.append(("xor", s1sq, d3s))
    arena.cleanups.append(("xor", ps, d3s))
    c2s = arena.mul(d3s, inv1)
    xor_word(builder, s1, c2s)
    arena.cleanups.append(("xor", s1, c2s))

    c1s2 = arena.mul(s3, inv2)
    alpha = arena.mul(d3b, invd2)
    c1f = arena.copy(r0)
    xor_word(builder, alpha, c1f)
    arena.cleanups.append(("xor", alpha, c1f))
    p_alpha = arena.mul(alpha, r0)
    c2f = arena.copy(q)
    xor_word(builder, p_alpha, c2f)
    arena.cleanups.append(("xor", p_alpha, c2f))
    c3a = arena.mul(d3a, inv0)

    zeroes = [arena.zero_flag(word) for word in (s0, s1, s2, s3)]
    zd2 = arena.zero_flag(d2)
    zd3a = arena.zero_flag(d3a)
    z0, z1, z2, z3 = zeroes
    bflags = [
        arena.and_flag([z0, z1, z2, z3], [1, 1, 1, 1]),
        arena.and_flag([z0, z1, z2, z3], [1, 1, 1, 0]),
        arena.and_flag([z0, z1, z2], [1, 1, 0]),
        arena.and_flag([z0, z1], [1, 0]),
        arena.and_flag([z0, zd2, zd3a], [0, 1, 1]),
        arena.and_flag([z0, zd2, zd3a], [0, 1, 0]),
        arena.and_flag([z0, zd2], [0, 0]),
    ]
    by_name = dict(zip((name for name, _, _ in BRANCHES), bflags))

    controlled_word_xor(builder, by_name["L3_shift2"], c1s2, c1)
    controlled_word_xor(builder, by_name["L2_shift3"], c1s, c1)
    for name in ("L1_shift4", "L3_shift1"):
        controlled_word_xor(builder, by_name[name], r0, c1)
    controlled_word_xor(builder, by_name["L2_shift2"], c1f, c1)
    controlled_word_xor(builder, by_name["L2_shift3"], c2s, c2)
    controlled_word_xor(builder, by_name["L2_shift2"], c2f, c2)
    controlled_word_xor(builder, by_name["L3_shift2"], s2, c3)
    controlled_word_xor(builder, by_name["L3_shift1"], c3a, c3)
    controlled_word_xor(builder, by_name["L4_shift1"], s3, c4)
    for name in ("L3_shift1", "L2_shift2"):
        controlled_word_xor(builder, by_name[name], r0, r)

    for name, lvalue, shvalue in BRANCHES:
        flag = by_name[name]
        if name == "L0_shift5":
            builder.cx(flag, last[0])
        elif name == "L4_shift1":
            controlled_word_xor(builder, flag, s3, last)
        elif name == "L3_shift2":
            controlled_word_xor(builder, flag, s2, last)
        elif name == "L2_shift3":
            controlled_word_xor(builder, flag, s1, last)
        elif name == "L1_shift4":
            controlled_word_xor(builder, flag, s0, last)
        elif name == "L3_shift1":
            controlled_word_xor(builder, flag, d3a, last)
        elif name == "L2_shift2":
            controlled_word_xor(builder, flag, d2, last)
        for index in range(3):
            if lvalue >> index & 1:
                builder.cx(flag, linear[index])
            if shvalue >> index & 1:
                builder.cx(flag, shift[index])


def forward_state_xor(builder, inputs, outputs):
    arena = TempArena(builder)
    _branch_outputs(builder, inputs, outputs, None, arena)
    arena.cleanup()


def state_to_prefix_xor(builder, outputs, inputs):
    """XOR the inverse state map into clean prefix target registers."""
    c1, c2, c3, c4, r, last, linear, shift = outputs
    arena = TempArena(builder)
    controls = list(linear) + list(shift)
    bflags = []
    for _, lvalue, shvalue in BRANCHES:
        values = [(lvalue >> i) & 1 for i in range(3)] + [(shvalue >> i) & 1 for i in range(3)]
        bflags.append(arena.and_flag(controls, values))
    by_name = dict(zip((name for name, _, _ in BRANCHES), bflags))
    s0, s1, s2, s3 = inputs

    controlled_word_xor(builder, by_name["L4_shift1"], c4, s3)
    controlled_word_xor(builder, by_name["L3_shift2"], c3, s2)
    p = arena.mul(c1, c3)
    controlled_word_xor(builder, by_name["L3_shift2"], p, s3)

    # L=2, shift=3
    b = last
    controlled_word_xor(builder, by_name["L2_shift3"], b, s1)
    p = arena.mul(c1, b)
    controlled_word_xor(builder, by_name["L2_shift3"], p, s2)
    c2plusb = arena.copy(c2)
    xor_word(builder, b, c2plusb)
    arena.cleanups.append(("xor", b, c2plusb))
    d3 = arena.mul(b, c2plusb)
    s2value = arena.copy(p)
    p2 = arena.mul(c1, s2value)
    bsq = arena.square(b)
    s3value = arena.copy(d3)
    xor_word(builder, p2, s3value)
    xor_word(builder, bsq, s3value)
    arena.cleanups.append(("xor", bsq, s3value))
    arena.cleanups.append(("xor", p2, s3value))
    controlled_word_xor(builder, by_name["L2_shift3"], s3value, s3)

    # L=1, shift=4
    controlled_word_xor(builder, by_name["L1_shift4"], b, s0)
    s1value = arena.mul(c1, b)
    controlled_word_xor(builder, by_name["L1_shift4"], s1value, s1)
    s2value1 = arena.mul(c1, s1value)
    controlled_word_xor(builder, by_name["L1_shift4"], s2value1, s2)
    s3value1 = arena.mul(c1, s2value1)
    controlled_word_xor(builder, by_name["L1_shift4"], s3value1, s3)

    # L=3, shift=1
    invc3 = arena.inverse(c3)
    s0value3 = arena.mul(b, invc3)
    controlled_word_xor(builder, by_name["L3_shift1"], s0value3, s0)
    s1value3 = arena.mul(r, s0value3)
    controlled_word_xor(builder, by_name["L3_shift1"], s1value3, s1)
    s2value3 = arena.mul(r, s1value3)
    controlled_word_xor(builder, by_name["L3_shift1"], s2value3, s2)
    bs2 = arena.mul(r, s2value3)
    s3value3 = arena.copy(b)
    xor_word(builder, bs2, s3value3)
    arena.cleanups.append(("xor", bs2, s3value3))
    controlled_word_xor(builder, by_name["L3_shift1"], s3value3, s3)

    # L=2, shift=2
    alpha = arena.copy(c1)
    xor_word(builder, r, alpha)
    arena.cleanups.append(("xor", r, alpha))
    arho = arena.mul(alpha, r)
    e = arena.copy(c2)
    xor_word(builder, arho, e)
    arena.cleanups.append(("xor", arho, e))
    inve = arena.inverse(e)
    s0value2 = arena.mul(b, inve)
    controlled_word_xor(builder, by_name["L2_shift2"], s0value2, s0)
    s1value2 = arena.mul(r, s0value2)
    controlled_word_xor(builder, by_name["L2_shift2"], s1value2, s1)
    bplus = arena.copy(b)
    ps1 = arena.mul(r, s1value2)
    xor_word(builder, ps1, bplus)
    arena.cleanups.append(("xor", ps1, bplus))
    controlled_word_xor(builder, by_name["L2_shift2"], bplus, s2)
    ab = arena.mul(alpha, b)
    ps2 = arena.mul(r, bplus)
    es1 = arena.mul(e, s1value2)
    s3value2 = arena.copy(ab)
    xor_word(builder, ps2, s3value2)
    xor_word(builder, es1, s3value2)
    arena.cleanups.append(("xor", es1, s3value2))
    arena.cleanups.append(("xor", ps2, s3value2))
    controlled_word_xor(builder, by_name["L2_shift2"], s3value2, s3)

    arena.cleanup()


def metadata() -> str:
    lines = []
    labels = ["S0", "S1", "S2", "S3", "C1", "C2", "C3", "C4", "B1", "last"]
    for register, label in enumerate(labels):
        base = 12 * register
        lines.append(f'REGISTER r{register} "{label}"')
        lines.extend(f"APPEND_TO_REGISTER q{base + bit} r{register}" for bit in range(12))
    lines.append('REGISTER r10 "L"')
    lines.extend(f"APPEND_TO_REGISTER q{120 + bit} r10" for bit in range(3))
    lines.append('REGISTER r11 "shift"')
    lines.extend(f"APPEND_TO_REGISTER q{123 + bit} r11" for bit in range(3))
    return "\n".join(lines)


def build(mode: str, path: Path):
    builder = km.CircuitBuilder()
    inputs = [builder.alloc_qubits(12) for _ in range(4)]
    outputs = [builder.alloc_qubits(12) for _ in range(6)]
    linear = builder.alloc_qubits(3)
    shift = builder.alloc_qubits(3)
    state = [*outputs, linear, shift]
    if mode == "encode":
        forward_state_xor(builder, inputs, state)
        state_to_prefix_xor(builder, state, inputs)
    elif mode == "decode":
        state_to_prefix_xor(builder, state, inputs)
        forward_state_xor(builder, inputs, state)
    elif mode == "roundtrip":
        forward_state_xor(builder, inputs, state)
        state_to_prefix_xor(builder, state, inputs)
        state_to_prefix_xor(builder, state, inputs)
        forward_state_xor(builder, inputs, state)
    elif mode == "oracle":
        forward_state_xor(builder, inputs, state)
    else:
        raise ValueError(mode)
    circuit = km.Circuit(metadata()) + builder.finish_circuit()
    circuit.to_file(str(path), format="kmb")
    return circuit, inputs, state


def words_to_bits(words: np.ndarray) -> np.ndarray:
    return ((words[:, :, None] >> np.arange(12, dtype=np.uint16)) & 1).transpose(1, 2, 0).reshape(48, len(words)).astype(bool)


def state_to_bits(states) -> np.ndarray:
    data = np.zeros((len(states), 78), dtype=np.uint8)
    for row, state in enumerate(states):
        c, backup, linear, shift, last = state
        packed = list(c) + [0] * (4 - len(c)) + [backup[0] if backup else 0, last]
        for word_index, value in enumerate(packed):
            data[row, 12 * word_index : 12 * (word_index + 1)] = (value >> np.arange(12)) & 1
        data[row, 72:75] = (linear >> np.arange(3)) & 1
        data[row, 75:78] = (shift >> np.arange(3)) & 1
    return data.T.astype(bool)


def bits_to_state(bits: np.ndarray):
    rows = bits[:72].T.reshape(bits.shape[1], 6, 12).astype(np.uint16)
    values = (rows * (np.uint16(1) << np.arange(12, dtype=np.uint16)[None, None, :])).sum(axis=2)
    metadata = bits[72:78].T.astype(np.uint8)
    linear = (metadata[:, :3] * (1 << np.arange(3, dtype=np.uint8))).sum(axis=1)
    shift = (metadata[:, 3:] * (1 << np.arange(3, dtype=np.uint8))).sum(axis=1)
    out = []
    for row in range(bits.shape[1]):
        c = tuple(int(v) for v in values[row, :4])
        while c and c[-1] == 0:
            c = c[:-1]
        backup = (int(values[row, 4]),) if values[row, 4] else ()
        out.append((c, backup, int(linear[row]), int(shift[row]), int(values[row, 5])))
    return out


def simulate(circuit, inputs, state, values, expected, initial_state=None, want_mode="encode"):
    batch = len(values)
    sim = km.Simulator(batch_size=batch, seed=3932026, debug_print=False, counting_operations=True)
    sim.use_same_registers_as(circuit)
    input_wires = km.array([q for word in inputs for q in word])
    state_wires = km.array([q for word in state[:6] for q in word] + list(state[6]) + list(state[7]))
    if want_mode in ("encode", "roundtrip", "oracle"):
        sim.write_across_shots(input_wires, words_to_bits(values))
    if initial_state is not None:
        sim.write_across_shots(state_wires, initial_state)
    sim.do(circuit)
    actual_input = sim.read_across_shots(input_wires)
    actual_state = sim.read_across_shots(state_wires)
    scratch = sim.read_across_shots(km.array([km.q(q) for q in range(126, circuit.num_qubits)]))
    phase = sim.read_phase_flipped_across_shots()
    if want_mode == "encode":
        valid = np.array_equal(actual_state, expected) and not np.any(actual_input)
    elif want_mode == "oracle":
        valid = np.array_equal(actual_state, expected) and np.array_equal(actual_input, words_to_bits(values))
    elif want_mode == "decode":
        valid = np.array_equal(actual_input, words_to_bits(values)) and not np.any(actual_state)
    else:
        valid = np.array_equal(actual_input, words_to_bits(values)) and not np.any(actual_state)
    return {
        "matches_expected": valid,
        "input_zero": not np.any(actual_input),
        "state_zero": not np.any(actual_state),
        "scratch_clean": not np.any(scratch),
        "phase_flips": int(np.count_nonzero(phase)),
        "dynamic_paid_toffolis": int(sim.operation_statistics().num_toffoli_like),
    }


def main() -> None:
    small_field = bm.GF2Field(2, 0b111)
    small_prefixes = list(itertools.product(range(4), repeat=4))
    small_states = [bm.bm_prefix_states(prefix, small_field)[-1].key() for prefix in small_prefixes]

    embedding_root = next(
        value for value in range(FIELD.order)
        if FIELD.mul(value, value) ^ value ^ 1 == 0
    )
    embedding = (0, 1, embedding_root, embedding_root ^ 1)
    embedded_prefixes = [tuple(embedding[value] for value in prefix) for prefix in small_prefixes]
    embedded_states = [bm.bm_prefix_states(prefix, FIELD)[-1].key() for prefix in embedded_prefixes]
    for small_state, embedded_state in zip(small_states, embedded_states):
        c, backup, linear, shift, last = small_state
        mapped = (
            tuple(embedding[value] for value in c),
            tuple(embedding[value] for value in backup),
            linear,
            shift,
            embedding[last],
        )
        assert mapped == embedded_state

    rng = random.Random(3932026)
    gf12_prefixes = [
        (0, 0, 0, 0), (0, 0, 0, 1), (0, 0, 1, 0), (0, 1, 0, 0),
        (1, 0, 0, 0), (1, 1, 0, 1), (4095, 0, 0, 1), (4095, 4095, 4095, 4095),
    ]
    gf12_prefixes.extend(tuple(rng.randrange(FIELD.order) for _ in range(4)) for _ in range(56))
    gf12_states = [bm.bm_prefix_states(prefix, FIELD)[-1].key() for prefix in gf12_prefixes]

    values = np.asarray(gf12_prefixes, dtype=np.uint16)
    expected = state_to_bits(gf12_states)
    oracle_path = OUT / "state_oracle.kmb"
    oracle, inputs, state = build("oracle", oracle_path)
    oracle_result = simulate(oracle, inputs, state, values, expected, want_mode="oracle")
    assert oracle_result["matches_expected"]
    assert oracle_result["scratch_clean"] and oracle_result["phase_flips"] == 0

    gf4_values = np.asarray(embedded_prefixes, dtype=np.uint16)
    gf4_expected = state_to_bits(embedded_states)
    gf4_oracle_result = simulate(oracle, inputs, state, gf4_values, gf4_expected, want_mode="oracle")
    assert gf4_oracle_result["matches_expected"]
    assert gf4_oracle_result["scratch_clean"] and gf4_oracle_result["phase_flips"] == 0

    encode_path = OUT / "state_encode.kmb"
    encode, inputs, state = build("encode", encode_path)
    encode_result = simulate(encode, inputs, state, values, expected, want_mode="encode")
    assert encode_result["matches_expected"]
    assert encode_result["scratch_clean"] and encode_result["phase_flips"] == 0

    decode_path = OUT / "state_decode.kmb"
    decode, inputs, state = build("decode", decode_path)
    decode_result = simulate(
        decode, inputs, state, values, expected, initial_state=expected, want_mode="decode"
    )
    assert decode_result["matches_expected"]
    assert decode_result["scratch_clean"] and decode_result["phase_flips"] == 0

    roundtrip_path = OUT / "state_roundtrip.kmb"
    roundtrip, inputs, state = build("roundtrip", roundtrip_path)
    roundtrip_result = simulate(roundtrip, inputs, state, values, expected, want_mode="roundtrip")
    assert roundtrip_result["matches_expected"]
    assert roundtrip_result["scratch_clean"] and roundtrip_result["phase_flips"] == 0
    gf4_roundtrip_result = simulate(
        roundtrip, inputs, state, gf4_values, gf4_expected, want_mode="roundtrip"
    )
    assert gf4_roundtrip_result["matches_expected"]
    assert gf4_roundtrip_result["scratch_clean"] and gf4_roundtrip_result["phase_flips"] == 0

    receipt = {
        "experiment": "exp-393",
        "status": "PASS_EXACT_STATE_ORACLE_AND_ROUNDTRIP_OVER_Q78_TARGET_MISSED",
        "scope": "Exact 48-bit prefix to fixed 78-bit BM-state XOR oracle, its inverse, and reversible encode/decode composition. The prefix and state are separate live registers.",
        "packing": "C1,C2,C3,C4,B1,last_discrepancy,L[0:3],shift[0:3], little-endian within field words.",
        "target_gate": {
            "desired_peak_qubits": 78,
            "actual_peak_qubits": int(roundtrip.num_qubits),
            "prefix_bits": 48,
            "state_bits": 78,
            "extra_workspace_qubits_above_state_floor": int(roundtrip.num_qubits) - 78,
            "fit": int(roundtrip.num_qubits) <= 78,
        },
        "checks": {
            "gf2_2_exhaustive_prefixes": len(small_prefixes),
            "gf2_2_state_model_cases": len(small_states),
            "gf2_2_embedding_root_in_gf2_12": embedding_root,
            "gf2_12_deterministic_prefixes": len(gf12_prefixes),
            "state_oracle_matches_model": oracle_result["matches_expected"],
            "gf2_2_embedded_oracle_matches_model": gf4_oracle_result["matches_expected"],
            "encode_clears_prefix_and_matches_state": encode_result["matches_expected"],
            "decode_restores_prefix_and_clears_state": decode_result["matches_expected"],
            "roundtrip_restores_prefix_and_clears_state": roundtrip_result["matches_expected"],
            "gf2_2_embedded_roundtrip_restores_prefix": gf4_roundtrip_result["matches_expected"],
            "scratch_clean": all(result["scratch_clean"] for result in (oracle_result, gf4_oracle_result, encode_result, decode_result, roundtrip_result, gf4_roundtrip_result)),
            "phase_flips": sum(result["phase_flips"] for result in (oracle_result, gf4_oracle_result, encode_result, decode_result, roundtrip_result, gf4_roundtrip_result)),
        },
        "circuits": {
            "oracle": {"qubits": int(oracle.num_qubits), "static_paid_toffolis": int(oracle.operation_statistics().num_toffoli_like), "path": oracle_path.name, **oracle_result},
            "gf2_2_embedded_oracle": gf4_oracle_result,
            "encode": {"qubits": int(encode.num_qubits), "static_paid_toffolis": int(encode.operation_statistics().num_toffoli_like), "path": encode_path.name, **encode_result},
            "decode": {"qubits": int(decode.num_qubits), "static_paid_toffolis": int(decode.operation_statistics().num_toffoli_like), "path": decode_path.name, **decode_result},
            "roundtrip": {"qubits": int(roundtrip.num_qubits), "static_paid_toffolis": int(roundtrip.operation_statistics().num_toffoli_like), "path": roundtrip_path.name, **roundtrip_result},
            "gf2_2_embedded_roundtrip": gf4_roundtrip_result,
        },
        "conclusion": "The exact state function and inverse compile and simulate with clean scratch and zero phase flips. The implementation retains the 48-bit prefix beside the 78-bit state, so it misses the Q=78 in-place target. This is a correctness baseline, not a usable DQI width improvement.",
    }
    RECEIPT.write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(receipt, indent=2))


if __name__ == "__main__":
    main()
