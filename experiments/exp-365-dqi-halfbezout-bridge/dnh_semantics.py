"""Semantic prototype for the #246 (D,N) <-> (D,H) coordinate change.

This validates a reversible *function* and its invalid-D identity extension.
It is not a quantum/KickMix circuit and intentionally reports no gate cost.
"""
from __future__ import annotations

import json
import random
from pathlib import Path

MOD = 0x1053
Q = 1 << 12
ORDER = Q - 1
NCOEFF = 35


def gf_mul(a: int, b: int) -> int:
    out = 0
    while b:
        if b & 1:
            out ^= a
        b >>= 1
        a <<= 1
        if a & Q:
            a ^= MOD
    return out


def gf_pow(a: int, e: int) -> int:
    out = 1
    while e:
        if e & 1:
            out = gf_mul(out, a)
        a = gf_mul(a, a)
        e >>= 1
    return out


def gf_inv(a: int) -> int:
    if not a:
        raise ZeroDivisionError("GF(2^12) inverse of zero")
    return gf_pow(a, ORDER - 1)


def trim(a: list[int]) -> list[int]:
    while a and a[-1] == 0:
        a.pop()
    return a


def padd(a: list[int], b: list[int]) -> list[int]:
    out = [0] * max(len(a), len(b))
    for i, x in enumerate(a):
        out[i] ^= x
    for i, x in enumerate(b):
        out[i] ^= x
    return trim(out)


def pmul(a: list[int], b: list[int]) -> list[int]:
    if not a or not b:
        return []
    out = [0] * (len(a) + len(b) - 1)
    for i, x in enumerate(a):
        for j, y in enumerate(b):
            out[i + j] ^= gf_mul(x, y)
    return trim(out)


def pdivrem(a: list[int], b: list[int]) -> tuple[list[int], list[int]]:
    if not b:
        raise ZeroDivisionError("polynomial division by zero")
    rem = a[:]
    quotient = [0] * max(0, len(a) - len(b) + 1)
    lead_inv = gf_inv(b[-1])
    while rem and len(rem) >= len(b):
        shift = len(rem) - len(b)
        scale = gf_mul(rem[-1], lead_inv)
        quotient[shift] = scale
        for j, coeff in enumerate(b):
            rem[shift + j] ^= gf_mul(scale, coeff)
        trim(rem)
    return trim(quotient), rem


def pgcd(a: list[int], b: list[int]) -> list[int]:
    a, b = trim(a[:]), trim(b[:])
    while b:
        _, r = pdivrem(a, b)
        a, b = b, r
    if not a:
        return []
    scale = gf_inv(a[-1])
    return trim([gf_mul(scale, x) for x in a])


def pinvmod(a: list[int], b: list[int]) -> list[int]:
    r0, r1 = b[:], pdivrem(a, b)[1]
    t0, t1 = [], [1]
    while r1:
        q, r2 = pdivrem(r0, r1)
        r0, r1 = r1, r2
        t0, t1 = t1, padd(t0, pmul(q, t1))
    if len(r0) != 1:
        raise ValueError("non-coprime polynomials")
    scale = gf_inv(r0[0])
    return pdivrem([gf_mul(scale, x) for x in t0], b)[1]


def split_squares(d: list[int]) -> tuple[list[int], list[int]]:
    # In characteristic two, sqrt(z)=z^(2^11) in GF(2^12).
    a = trim([gf_pow(x, 1 << 11) for x in d[0::2]])
    b = trim([gf_pow(x, 1 << 11) for x in d[1::2]])
    return a, b


def valid_d(d: list[int]) -> tuple[list[int], list[int]] | None:
    if len(d) != 36 or d[-1] != 1:
        return None
    a, b = split_squares(d)
    if len(b) != 18 or b[-1] != 1 or pgcd(a, b) != [1]:
        return None
    return a, b


def forward(d: list[int], n: list[int]) -> tuple[list[int], bool]:
    if len(n) != NCOEFF:
        raise ValueError("N must be 35 field coefficients")
    ab = valid_d(d)
    if ab is None:
        return n[:], False  # totalized fallback: identity on invalid D
    a, b = ab
    p0 = trim([gf_pow(n[2 * i], 1 << 11) for i in range(18)])
    p1 = trim([gf_pow(n[2 * i + 1], 1 << 11) for i in range(17)])
    c = pinvmod(a, b)
    u = pdivrem(pmul(p0, c), b)[1]
    t = pdivrem(pmul(p1, c), b)[1]
    q0 = p0[17] if len(p0) > 17 else 0
    h = [q0] + t + [0] * (17 - len(t)) + u + [0] * (17 - len(u))
    assert len(h) == NCOEFF
    return h, True


def inverse(d: list[int], h: list[int]) -> tuple[list[int], bool]:
    if len(h) != NCOEFF:
        raise ValueError("H must be 35 field coefficients")
    ab = valid_d(d)
    if ab is None:
        return h[:], False
    a, b = ab
    q0, t, u = h[0], h[1:18], h[18:35]
    p0rem = pdivrem(pmul(a, u), b)[1]
    p0 = padd([gf_mul(q0, x) for x in b], p0rem)
    p1 = pdivrem(pmul(a, t), b)[1]
    n = [0] * NCOEFF
    for i, x in enumerate(p0):
        if i >= 18:
            raise AssertionError("P0 exceeded degree 17")
        n[2 * i] = gf_mul(x, x)
    for i, x in enumerate(p1):
        if i >= 17:
            raise AssertionError("P1 exceeded degree 16")
        n[2 * i + 1] = gf_mul(x, x)
    return n, True


def random_split_locator(rng: random.Random) -> list[int]:
    # Degree-35 squarefree split D, built from distinct nonzero GF roots.
    roots = rng.sample(range(1, Q), 35)
    d = [1]
    for root in roots:
        d = pmul(d, [root, 1])
    assert len(d) == 36 and d[-1] == 1 and valid_d(d) is not None
    return d


def run() -> dict[str, object]:
    rng = random.Random(365246247)
    legal = 64
    for _ in range(legal):
        d = random_split_locator(rng)
        n = [rng.randrange(Q) for _ in range(NCOEFF)]
        h, ok1 = forward(d, n)
        n2, ok2 = inverse(d, h)
        h2, ok3 = forward(d, n2)
        assert ok1 and ok2 and ok3 and n2 == n and h2 == h

    # Singular D: A=B=monic degree 17 gives gcd(A,B)=B, so the
    # explicit invalid-domain identity extension must preserve N exactly.
    b = [rng.randrange(Q) for _ in range(17)] + [1]
    d_bad = padd(pmul(b, b), [0] + pmul(b, b))
    assert len(d_bad) == 36 and d_bad[-1] == 1 and valid_d(d_bad) is None
    n_bad = [rng.randrange(Q) for _ in range(NCOEFF)]
    h_bad, ok1 = forward(d_bad, n_bad)
    n_bad2, ok2 = inverse(d_bad, h_bad)
    assert not ok1 and not ok2 and h_bad == n_bad and n_bad2 == n_bad

    return {
        "scope": "classical semantics only; not a KMB circuit",
        "field": {"degree": 12, "modulus": hex(MOD)},
        "legal_roundtrips": legal,
        "invalid_identity_roundtrips": 1,
        "data_width_bits": 840,
        "output_reuses_same_420_bit_N_register": True,
        "available_native_ancillas_qubits": 60,
        "native_workspace_qubits_measured": None,
        "native_gate_count_measured": None,
        "note": "The reversible extension is a bijection by definition; its validity flag and conditional modular inverse have no ≤60-qubit native synthesis here.",
    }


if __name__ == "__main__":
    result = run()
    Path(__file__).with_name("result.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result, indent=2))
