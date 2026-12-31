"""Classical semantic screen for the shifted-variable Dialog domain repair."""
from __future__ import annotations

import importlib.util
import json
import math
import random
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
SPEC = importlib.util.spec_from_file_location(
    "exp365_dnh", ROOT / "experiments/exp-365-dqi-halfbezout-bridge/dnh_semantics.py"
)
dnh = importlib.util.module_from_spec(SPEC)
assert SPEC and SPEC.loader
SPEC.loader.exec_module(dnh)


def peval(poly: list[int], x: int) -> int:
    value = 0
    for coefficient in reversed(poly):
        value = dnh.gf_mul(value, x) ^ coefficient
    return value


def shift(poly: list[int], alpha: int) -> list[int]:
    """Return p(t+alpha); in characteristic two this also reverses the shift."""
    out = [0] * len(poly)
    for degree, coefficient in enumerate(poly):
        for power in range(degree + 1):
            if math.comb(degree, power) & 1:
                out[power] ^= dnh.gf_mul(
                    coefficient, dnh.gf_pow(alpha, degree - power)
                )
    return dnh.trim(out)


def shifted_divide(a: list[int], b: list[int], c: list[int]) -> tuple[list[int], int]:
    alpha = next(alpha for alpha in range(18) if peval(b, alpha) != 0)
    a2, b2, c2 = shift(a, alpha), shift(b, alpha), shift(c, alpha)
    constant = b2[0]
    t_inverse = [dnh.gf_mul(dnh.gf_inv(constant), value) for value in b2[1:]]
    assert dnh.pdivrem(dnh.pmul([0, 1], t_inverse), b2)[1] == [1]
    inverse = dnh.pinvmod(a2, b2)
    result = dnh.pdivrem(dnh.pmul(c2, inverse), b2)[1]
    return shift(result, alpha), alpha


def run() -> dict[str, object]:
    rng = random.Random(3662510)
    cases = 0
    shifts: set[int] = set()

    # Explicit legal case with X | B and all 35 distinct roots in GF(2^12).
    a, b = [1], [0] * 17 + [1]
    d = [1] + [0] * 34 + [1]
    assert dnh.valid_d(d) == (a, b)
    roots = [x for x in range(1, dnh.Q) if dnh.gf_pow(x, 35) == 1]
    assert len(roots) == 35 and b[0] == 0
    c = [rng.randrange(dnh.Q) for _ in range(17)]
    got, alpha = shifted_divide(a, b, c)
    assert got == c
    shifts.add(alpha)
    cases += 1

    for _ in range(64):
        d = dnh.random_split_locator(rng)
        pair = dnh.valid_d(d)
        assert pair is not None
        a, b = pair
        inverse = dnh.pinvmod(a, b)
        for size in (18, 17):
            c = [rng.randrange(dnh.Q) for _ in range(size)]
            expected = dnh.pdivrem(dnh.pmul(c, inverse), b)[1]
            got, alpha = shifted_divide(a, b, c)
            assert got == expected
            shifts.add(alpha)
            cases += 1

    return {
        "scope": "classical semantics only; no Dialog or KMB circuit",
        "field": "GF(2^12), multiplicative order 4095",
        "candidate_alpha_values": list(range(18)),
        "counterexample": "A=1, B=X^17, D=1+X^35",
        "counterexample_distinct_roots": len(roots),
        "shifted_unit_checks": cases,
        "modular_division_matches": cases,
        "alpha_values_selected": sorted(shifts),
        "reversible_alpha_selection_compiled": False,
        "native_qubits_measured": None,
        "native_gates_measured": None,
    }


if __name__ == "__main__":
    result = run()
    target = Path(__file__).with_name("shifted-semantics-result.json")
    target.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2))
