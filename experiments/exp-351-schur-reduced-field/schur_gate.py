"""Small-field check of the DQI Bezout-matrix Schur identity.

The coefficient and block layouts mirror the equation documented by
src/dqi/qv2_m4/kit/repo/src/dqi_math/model.py::bez_solve, but all arithmetic
and matrix construction here are standalone. No verifier or production
decoder code is imported.
"""
from __future__ import annotations

from itertools import product
import json
from pathlib import Path
import random


def gf_mul(a: int, b: int, degree: int, modulus: int) -> int:
    out = 0
    top = 1 << degree
    while b:
        if b & 1:
            out ^= a
        b >>= 1
        a <<= 1
        if a & top:
            a ^= modulus
    return out


def poly_trim(a: list[int]) -> list[int]:
    while a and a[-1] == 0:
        a.pop()
    return a


def poly_mul(a: list[int], b: list[int], degree: int, modulus: int) -> list[int]:
    if not a or not b:
        return []
    out = [0] * (len(a) + len(b) - 1)
    for i, x in enumerate(a):
        for j, y in enumerate(b):
            out[i + j] ^= gf_mul(x, y, degree, modulus)
    return poly_trim(out)


def poly_divmod(a: list[int], b: list[int], degree: int, modulus: int) -> tuple[list[int], list[int]]:
    a, b = poly_trim(a[:]), poly_trim(b[:])
    if not b:
        raise ZeroDivisionError
    order = (1 << degree) - 1
    exp = [0] * (2 * order)
    log = [-1] * (1 << degree)
    value = 1
    for i in range(order):
        exp[i] = value
        log[value] = i
        value = gf_mul(value, 2, degree, modulus)
    exp[order:] = exp[:order]

    def inv(x: int) -> int:
        if not x:
            raise ZeroDivisionError
        return exp[(order - log[x]) % order]

    q = [0] * max(0, len(a) - len(b) + 1)
    while len(a) >= len(b):
        shift = len(a) - len(b)
        factor = gf_mul(a[-1], inv(b[-1]), degree, modulus)
        q[shift] = factor
        for i, coeff in enumerate(b):
            a[i + shift] ^= gf_mul(factor, coeff, degree, modulus)
        poly_trim(a)
    return poly_trim(q), a


def bezout(a: list[int], b: list[int], n: int, degree: int, modulus: int) -> list[list[int]]:
    aa = a + [0] * (n + 1 - len(a))
    bb = b + [0] * (n + 1 - len(b))
    matrix = [[0] * n for _ in range(n)]
    for i in range(1, n + 1):
        for j in range(i):
            coeff = gf_mul(aa[i], bb[j], degree, modulus) ^ gf_mul(aa[j], bb[i], degree, modulus)
            for offset in range(i - j):
                matrix[i - 1 - offset][j + offset] ^= coeff
    return matrix


def mat_mul(a: list[list[int]], b: list[list[int]], degree: int, modulus: int) -> list[list[int]]:
    rows, inner, cols = len(a), len(b), len(b[0])
    assert all(len(row) == inner for row in a)
    assert all(len(row) == cols for row in b)
    return [[
        _xor(gf_mul(a[i][k], b[k][j], degree, modulus) for k in range(inner))
        for j in range(cols)
    ] for i in range(rows)]


def _xor(values) -> int:
    out = 0
    for value in values:
        out ^= value
    return out


def transpose(a: list[list[int]]) -> list[list[int]]:
    return [list(row) for row in zip(*a)]


def schur_factor(a: list[int], b: list[int], n: int, degree: int, modulus: int):
    q, c = poly_divmod(a, b, degree, modulus)
    d = len(b) - 1
    k = n - d
    assert len(a) == n + 1 and len(b) == d + 1 and len(q) == k + 1 and len(c) <= d

    # The first d columns are e_0,...,e_(d-1); the remaining columns are
    # coefficient vectors of B, xB, ..., x^(k-1)B in degree < n.
    w = [[0] * n for _ in range(n)]
    for j in range(d):
        w[j][j] = 1
    for shift in range(k):
        for j, coeff in enumerate(b):
            w[j + shift][d + shift] = coeff

    low = bezout(b, c, d, degree, modulus) if d else []
    high = [[q[i + j + 1] if i + j + 1 < len(q) else 0 for j in range(k)] for i in range(k)]
    diagonal = [[0] * n for _ in range(n)]
    for i in range(d):
        for j in range(d):
            diagonal[i][j] = low[i][j]
    for i in range(k):
        for j in range(k):
            diagonal[d + i][d + j] = high[i][j]
    return w, diagonal, q, c


def check_case(a: list[int], b: list[int], n: int, degree: int, modulus: int) -> None:
    w, diagonal, _, _ = schur_factor(a, b, n, degree, modulus)
    reconstructed = mat_mul(mat_mul(w, diagonal, degree, modulus), transpose(w), degree, modulus)
    target = bezout(a, b, n, degree, modulus)
    assert reconstructed == target, {
        "A": a, "B": b, "target": target, "reconstructed": reconstructed,
    }


def run() -> dict:
    cases = {"gf4_exhaustive": 0, "gf8_deterministic": 0}
    # GF(4), polynomial x^2+x+1; all deg(A)=3 and deg(B) in {1,2}.
    for d in (1, 2):
        for a_low in product(range(4), repeat=3):
            for a_lead in range(1, 4):
                a = list(a_low) + [a_lead]
                for b_low in product(range(4), repeat=d):
                    for b_lead in range(1, 4):
                        b = list(b_low) + [b_lead]
                        check_case(a, b, 3, 2, 0b111)
                        cases["gf4_exhaustive"] += 1

    # GF(8), polynomial x^3+x+1; include k=1 and k=2, fixed seed.
    rng = random.Random(351)
    for _ in range(512):
        d = 1 + (rng.randrange(2))
        a = [rng.randrange(8) for _ in range(3)] + [rng.randrange(1, 8)]
        b = [rng.randrange(8) for _ in range(d)] + [rng.randrange(1, 8)]
        check_case(a, b, 3, 3, 0b1011)
        cases["gf8_deterministic"] += 1

    return {
        "status": "PASS_REDUCED_FIELD_SCHUR_IDENTITY",
        "cases": cases,
        "equation": "Bez_n(A,B)=W diag(Bez_d(B,C),H_Q) W^T; A=QB+C; H_Q[i,j]=Q[i+j+1]",
        "scope": "Algebraic identity only; no reversible circuit map or resource claim.",
        "fields": {"GF4_modulus": "0b111", "GF8_modulus": "0b1011"},
    }


if __name__ == "__main__":
    result = run()
    output = Path(__file__).with_name("results.json")
    output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2))
