"""Native reversible degree-one analogue of the two-payload D,N <-> D,H map."""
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
sys.path.insert(0, str(ARITHMETIC))
import kickmix as km

sys.modules["circ"] = km
import field as ar


MOD = 0x1053
FIELD = ar.field(12)
assert FIELD.modulus == MOD
SQ = ar.square_columns(12)
ROOT_COLUMNS = ar.inverse_columns(SQ)


def gf_mul(a: int, b: int) -> int:
    return FIELD.mul(a, b)


def gf_sqrt(a: int) -> int:
    out = a
    for _ in range(11):
        out = FIELD.square(out)
    return out


def locator_parts(d: tuple[int, int, int]) -> tuple[int, int, int]:
    """Decode D=A^2+X*B^2 for A=a0+a1*X, B=b0+X."""
    d0, d1, d2 = d
    return gf_sqrt(d0), gf_sqrt(d2), gf_sqrt(d1)


def norm_from_d(d: tuple[int, int, int]) -> tuple[int, int]:
    a0, a1, b0 = locator_parts(d)
    return a0 ^ gf_mul(a1, b0), b0


def forward_model(d: tuple[int, int, int], n: tuple[int, int, int]) -> tuple[int, int, int]:
    """Degree-one analogue, with identity extension when gcd(A,B) != 1."""
    rho, b0 = norm_from_d(d)
    if rho == 0:
        return n
    p0, p2, p1 = gf_sqrt(n[0]), gf_sqrt(n[1]), gf_sqrt(n[2])
    inv = FIELD.invert(rho)
    return p1, gf_mul(inv, p2), gf_mul(inv, p0 ^ gf_mul(b0, p1))


def inverse_model(d: tuple[int, int, int], h: tuple[int, int, int]) -> tuple[int, int, int]:
    rho, b0 = norm_from_d(d)
    if rho == 0:
        return h
    q0, t, u = h
    p0 = gf_mul(rho, u) ^ gf_mul(b0, q0)
    p2 = gf_mul(rho, t)
    p1 = q0
    return FIELD.square(p0), FIELD.square(p2), FIELD.square(p1)


def linear_ops(columns: list[int]) -> list[tuple[str, int, int]]:
    """Match field.linear_inplace's row-reduction schedule."""
    n = len(columns)
    rows = [sum(((c >> i) & 1) << j for j, c in enumerate(columns)) for i in range(n)]
    ops: list[tuple[str, int, int]] = []
    for j in range(n):
        pivot = next(i for i in range(j, n) if rows[i] >> j & 1)
        if pivot != j:
            rows[j], rows[pivot] = rows[pivot], rows[j]
            ops.append(("swap", pivot, j))
        for i in range(n):
            if i != j and rows[i] >> j & 1:
                rows[i] ^= rows[j]
                ops.append(("cx", j, i))
    return list(reversed(ops))


def controlled_swap(b, control, left, right) -> None:
    b.cx(left, right)
    b.ccx(control, right, left)
    b.cx(left, right)


def controlled_linear_inplace(b, word, columns: list[int], control) -> None:
    for op, left, right in linear_ops(columns):
        if op == "swap":
            controlled_swap(b, control, word[left], word[right])
        else:
            b.ccx(control, word[left], word[right])


def controlled_word_swap(b, control, left, right) -> None:
    for a, c in zip(left, right):
        controlled_swap(b, control, a, c)


def controlled_product_xor(b, control, x, y, target) -> None:
    product = b.alloc_qubits(12)
    ar.mul_xor(b, x, y, product)
    for p, t in zip(product, target):
        b.ccx(control, p, t)
    ar.mul_xor(b, x, y, product)
    b.free(product)


def controlled_scale_inplace(b, x, factor, reciprocal, control) -> None:
    """x <- factor*x when control=1, retaining clean scratch at return."""
    product = b.alloc_qubits(12)
    ar.mul_xor(b, factor, x, product)
    controlled_word_swap(b, control, x, product)
    ar.mul_xor(b, reciprocal, x, product)
    b.free(product)


def zero_toggle(b, word, target) -> None:
    """Toggle target iff word==0, using a clean 10-bit AND ladder."""
    b.x(word)
    ladder = b.alloc_qubits(10)
    b.ccx(word[0], word[1], ladder[0])
    for i in range(1, 10):
        b.ccx(ladder[i - 1], word[i + 1], ladder[i])
    b.ccx(ladder[9], word[11], target)
    for i in reversed(range(10)):
        if i:
            b.ccx(ladder[i - 1], word[i + 1], ladder[i])
        else:
            b.ccx(word[0], word[1], ladder[0])
    b.x(word)
    b.free(ladder)


def apply_map(b, d_words, n_words, reverse: bool) -> None:
    """Apply an identity-extended reversible two-payload transform in place."""
    for word in d_words:
        ar.linear_inplace(b, word, ROOT_COLUMNS)
    a0, b0, a1 = d_words[0], d_words[1], d_words[2]

    rho = b.alloc_qubits(12)
    ar.mul_xor(b, a1, b0, rho)
    b.cx(a0, rho)
    inv = ar.inverse(b, rho)
    zero = b.alloc_qubits(1)[0]
    zero_toggle(b, rho, zero)
    valid = b.alloc_qubits(1)[0]
    b.x(valid)
    b.cx(zero, valid)
    zero_toggle(b, rho, zero)
    b.free(zero)

    if reverse:
        controlled_scale_inplace(b, n_words[2], rho, inv, valid)
        controlled_scale_inplace(b, n_words[1], rho, inv, valid)
        controlled_product_xor(b, valid, b0, n_words[0], n_words[2])
        controlled_word_swap(b, valid, n_words[0], n_words[2])
        for word in n_words:
            controlled_linear_inplace(b, word, SQ, valid)
    else:
        for word in n_words:
            controlled_linear_inplace(b, word, ROOT_COLUMNS, valid)
        controlled_word_swap(b, valid, n_words[0], n_words[2])
        controlled_product_xor(b, valid, b0, n_words[0], n_words[2])
        controlled_scale_inplace(b, n_words[1], inv, rho, valid)
        controlled_scale_inplace(b, n_words[2], inv, rho, valid)

    b.x(valid)
    zero_toggle(b, rho, valid)
    b.free(valid)
    ar.erase_inverse(b, rho, inv)
    b.free(inv)
    b.cx(a0, rho)
    ar.mul_xor(b, a1, b0, rho)
    b.free(rho)
    for word in d_words:
        ar.linear_inplace(b, word, SQ)


def metadata() -> str:
    lines: list[str] = []
    for word in range(6):
        lines.append(f'REGISTER r{word} "W{word}"')
        lines.extend(f"APPEND_TO_REGISTER q{12 * word + bit} r{word}" for bit in range(12))
    return "\n".join(lines)


def build(roundtrip: bool, path: Path, reverse_only: bool = False):
    b = km.CircuitBuilder()
    d_words = [b.alloc_qubits(12) for _ in range(3)]
    n_words = [b.alloc_qubits(12) for _ in range(3)]
    if reverse_only:
        apply_map(b, d_words, n_words, reverse=True)
    else:
        apply_map(b, d_words, n_words, reverse=False)
        if roundtrip:
            apply_map(b, d_words, n_words, reverse=True)
    circuit = km.Circuit(metadata()) + b.finish_circuit()
    circuit.to_file(str(path), format="kmb")
    with path.open("rb") as f:
        digest = hashlib.file_digest(f, "sha256").hexdigest()
    return circuit, d_words, n_words, digest


def values_to_bits(values: np.ndarray) -> np.ndarray:
    return ((values[:, :, None] >> np.arange(12, dtype=np.uint16)) & 1).transpose(1, 2, 0).reshape(72, len(values)).astype(bool)


def bits_to_values(bits: np.ndarray) -> np.ndarray:
    words = bits.reshape(6, 12, bits.shape[1]).astype(np.uint16)
    return (words * (np.uint16(1) << np.arange(12, dtype=np.uint16)[None, :, None])).sum(axis=1).T


def simulator_check(circuit, d_words, n_words, values: np.ndarray):
    sim = km.Simulator(batch_size=len(values), seed=3942026, debug_print=False, counting_operations=True)
    sim.use_same_registers_as(circuit)
    data = km.array([q for word in d_words + n_words for q in word])
    sim.write_across_shots(data, values_to_bits(values))
    sim.do(circuit)
    actual = bits_to_values(sim.read_across_shots(data))
    scratch = sim.read_across_shots(km.array([km.q(q) for q in range(72, circuit.num_qubits)]))
    phase = sim.read_phase_flipped_across_shots()
    return actual, not np.any(scratch), phase, int(sim.operation_statistics().num_toffoli_like)


def make_cases() -> np.ndarray:
    rng = random.Random(3942026)
    cases: list[tuple[int, ...]] = []
    # Valid and invalid locator boundaries, including A=constant and A=0.
    for a0, a1, b0 in ((1, 0, 0), (1, 2, 0), (0, 1, 0), (5, 7, 11), (gf_mul(3, 9), 3, 9)):
        d = (FIELD.square(a0), FIELD.square(b0), FIELD.square(a1))
        for n in ((0, 0, 0), (1, 2, 3), (4095, 1234, 3210)):
            cases.append((*d, *n))
    # Random D,N pairs cover both gcd branches and arbitrary H values.
    while len(cases) < 96:
        d = tuple(rng.randrange(1 << 12) for _ in range(3))
        n = tuple(rng.randrange(1 << 12) for _ in range(3))
        cases.append((*d, *n))
    return np.asarray(cases, dtype=np.uint16)


def main() -> None:
    cases = make_cases()
    expected = np.asarray(
        [(*row[:3], *forward_model(tuple(int(x) for x in row[:3]), tuple(int(x) for x in row[3:]))) for row in cases],
        dtype=np.uint16,
    )
    encode_path = OUT / "degree1_dnh_encode.kmb"
    encode, d_words, n_words, encode_sha = build(False, encode_path)
    encoded, encode_clean, encode_phase, encode_paid = simulator_check(encode, d_words, n_words, cases)
    assert np.array_equal(encoded, expected)
    assert encode_clean and not np.any(encode_phase)

    inverse_values = cases.copy()
    inverse_expected = np.asarray(
        [(*row[:3], *inverse_model(tuple(int(x) for x in row[:3]), tuple(int(x) for x in row[3:]))) for row in inverse_values],
        dtype=np.uint16,
    )
    inverse_path = OUT / "degree1_dnh_inverse.kmb"
    inverse, di, hi, inverse_sha = build(False, inverse_path, reverse_only=True)
    decoded, inverse_clean, inverse_phase, inverse_paid = simulator_check(inverse, di, hi, inverse_values)
    assert np.array_equal(decoded, inverse_expected)
    assert inverse_clean and not np.any(inverse_phase)

    roundtrip_path = OUT / "degree1_dnh_encode_roundtrip.kmb"
    roundtrip, d2, n2, roundtrip_sha = build(True, roundtrip_path)
    restored, roundtrip_clean, roundtrip_phase, roundtrip_paid = simulator_check(roundtrip, d2, n2, cases)
    assert np.array_equal(restored, cases)
    assert roundtrip_clean and not np.any(roundtrip_phase)

    valid_count = sum(norm_from_d(tuple(int(x) for x in row[:3]))[0] != 0 for row in cases)
    receipt = {
        "experiment": "exp-394",
        "status": "PASS_DEGREE1_TWO_PAYLOAD_MAP_ONLY",
        "scope": "Native reversible GF(2^12) circuit for the degree-one polynomial analogue D,N <-> D,H; not the degree-17 #246 bridge and not a full DQI prefix.",
        "field": {"degree": 12, "modulus": hex(MOD)},
        "toy_layout": {
            "D_words": 3,
            "N_words": 3,
            "H_words": 3,
            "data_qubits": 72,
            "polynomial_degrees": {"A": 1, "B": 1, "P0": 1, "P1": 0},
            "identity_extension": "If rho=A(b0)=0, leave all three N words unchanged.",
            "legal_map": "H=(q0,T,U)=(p1,p2/rho,(p0+b0*p1)/rho), where N=(p0^2,p2^2,p1^2).",
            "inverse_map": "p1=q0, p2=rho*T, p0=rho*U+b0*q0; N=(p0^2,p2^2,p1^2).",
        },
        "checks": {
            "input_cases": len(cases),
            "valid_locator_cases": valid_count,
            "invalid_locator_cases": len(cases) - valid_count,
            "forward_matches_model": True,
            "inverse_matches_model": True,
            "model_roundtrip_restores_all_inputs": all(
                inverse_model(tuple(int(x) for x in row[:3]), forward_model(tuple(int(x) for x in row[:3]), tuple(int(x) for x in row[3:]))) == tuple(int(x) for x in row[3:])
                for row in cases
            ),
            "roundtrip_restores_all_inputs": True,
            "encode_scratch_clean": encode_clean,
            "inverse_scratch_clean": inverse_clean,
            "roundtrip_scratch_clean": roundtrip_clean,
            "encode_phase_flips": int(np.count_nonzero(encode_phase)),
            "inverse_phase_flips": int(np.count_nonzero(inverse_phase)),
            "roundtrip_phase_flips": int(np.count_nonzero(roundtrip_phase)),
        },
        "native_circuits": {
            "encode": {
                "kmb": encode_path.name,
                "sha256": encode_sha,
                "Q": int(encode.num_qubits),
                "extra_qubits_over_72_data": int(encode.num_qubits) - 72,
                "static_paid_toffolis": int(encode.operation_statistics().num_toffoli_like),
                "mean_dynamic_toffolis_on_sample": encode_paid / len(cases),
                "operations": len(encode),
            },
            "inverse": {
                "kmb": inverse_path.name,
                "sha256": inverse_sha,
                "Q": int(inverse.num_qubits),
                "extra_qubits_over_72_data": int(inverse.num_qubits) - 72,
                "static_paid_toffolis": int(inverse.operation_statistics().num_toffoli_like),
                "mean_dynamic_toffolis_on_sample": inverse_paid / len(cases),
                "operations": len(inverse),
            },
            "encode_then_decode": {
                "kmb": roundtrip_path.name,
                "sha256": roundtrip_sha,
                "Q": int(roundtrip.num_qubits),
                "extra_qubits_over_72_data": int(roundtrip.num_qubits) - 72,
                "static_paid_toffolis": int(roundtrip.operation_statistics().num_toffoli_like),
                "mean_dynamic_toffolis_on_sample": roundtrip_paid / len(cases),
                "operations": len(roundtrip),
            },
        },
        "resource_gate": {
            "full_degree17_target_Q": 900,
            "full_degree17_prefix_budget_mean_toffolis_per_direction": 70660,
            "full_degree17_workspace_budget_qubits": 60,
            "toy_Q_is_not_a_full_target_estimate": True,
            "decision": "This demonstrates the two-payload map and clean controls only at polynomial degree one. It does not establish the degree-17 fused Dialog schedule, its Q, or its score cost.",
        },
    }
    (OUT / "result.json").write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(receipt, indent=2))


if __name__ == "__main__":
    main()
