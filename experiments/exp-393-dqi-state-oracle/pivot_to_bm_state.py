"""Derive packed BM state from pivot-ratio code and compare with Exp-045."""
from __future__ import annotations

import importlib.util
import itertools
import json
import random
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parent
RECEIPT = OUT / "pivot_to_bm_state.json"
MODEL_PATH = ROOT / "experiments/exp-045/bm_state_model.py"
spec = importlib.util.spec_from_file_location("exp045_bm_state_for_pivot", MODEL_PATH)
assert spec and spec.loader
bm = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = bm
spec.loader.exec_module(bm)


def pivot_ratio_code(prefix, field):
    pivot = next((index for index, value in enumerate(prefix) if value), 4)
    if pivot == 4:
        return (0, 0, 0, 0), (1, 1, 1)
    value = prefix[pivot]
    inv_value = field.inv(value)
    words = [value, 0, 0, 0]
    for index in range(pivot + 1, 4):
        words[index] = field.mul(prefix[index], inv_value)
    return tuple(words), tuple(int(pivot > index) for index in range(3))


def packed_state_from_pivot(code, flags, field):
    a, r, t, u = code
    flags = tuple(flags)
    if flags == (0, 0, 0):
        pivot = 0
    elif flags == (1, 0, 0):
        pivot = 1
    elif flags == (1, 1, 0):
        pivot = 2
    elif flags == (1, 1, 1):
        pivot = 3 if a else 4
    else:
        raise ValueError(f"invalid pivot flags {flags}")

    if pivot == 0:
        r2 = field.mul(r, r)
        q = t ^ r2
        w = u ^ field.mul(r2, r)
        if q == 0:
            if w == 0:
                return ((r,) if r else (), (), 1, 4, a)
            return ((r, 0, w), (r,) if r else (), 3, 1, field.mul(a, w))
        alpha = field.mul(w, field.inv(q))
        c1 = r ^ alpha
        c2 = q ^ field.mul(alpha, r)
        coefficients = (c1, c2)
        while coefficients and coefficients[-1] == 0:
            coefficients = coefficients[:-1]
        return (coefficients, (r,) if r else (), 2, 2, field.mul(a, q))
    if pivot == 1:
        c1 = t
        c2 = u ^ field.mul(t, t)
        coefficients = (c1, c2)
        while coefficients and coefficients[-1] == 0:
            coefficients = coefficients[:-1]
        return (coefficients, (), 2, 3, a)
    if pivot == 2:
        return ((u, 0, a), (), 3, 2, a)
    if pivot == 3:
        return ((0, 0, 0, a), (), 4, 1, a)
    return ((), (), 0, 5, 1)


def compare(prefixes, field):
    for prefix in prefixes:
        code, flags = pivot_ratio_code(prefix, field)
        derived = packed_state_from_pivot(code, flags, field)
        modeled = bm.bm_prefix_states(prefix, field)[-1].key()
        if derived != modeled:
            return {
                "prefix": tuple(prefix),
                "pivot_code": code,
                "flags": flags,
                "derived": derived,
                "model": modeled,
            }
    return None


def main() -> None:
    gf4 = bm.GF2Field(2, 0b111)
    gf4_prefixes = list(itertools.product(range(4), repeat=4))
    mismatch_gf4 = compare(gf4_prefixes, gf4)
    assert mismatch_gf4 is None, json.dumps(mismatch_gf4)

    field = bm.GF2Field(12, 0x1053)
    rng = random.Random(4012026)
    gf12_prefixes = [
        (0, 0, 0, 0), (0, 0, 0, 1), (0, 0, 1, 0), (0, 1, 0, 0),
        (1, 0, 0, 0), (0, 4095, 1, 2), (4095, 0, 123, 456),
        (4095, 4095, 4095, 4095),
    ]
    gf12_prefixes.extend(
        tuple(rng.randrange(field.order) for _ in range(4)) for _ in range(504)
    )
    mismatch_gf12 = compare(gf12_prefixes, field)
    assert mismatch_gf12 is None, json.dumps(mismatch_gf12)

    receipt = {
        "experiment": "exp-393-pivot-to-bm-state",
        "status": "PASS_PIVOT_FORMULAS_MATCH_CLASSICAL_BM_MODEL_ON_CHECKED_SET",
        "scope": "Closed-form BM-state derivation from the first-nonzero pivot and trailing normalized ratios. This is a classical formula comparison; no circuit for the final BM-state conversion is claimed.",
        "definitions": {
            "pivot": "first nonzero prefix symbol S_p; p=4 for all-zero",
            "a": "S_p, or 0 for all-zero",
            "normalized_suffix": "R_j=S_j/a for j>p; unused entries are zero",
            "flags": "(p>0,p>1,p>2), with p=3 vs p=4 distinguished by a=0",
            "p0_auxiliary": "q=R2+R1^2; w=R3+R1^3",
        },
        "state_cases": {
            "p0_q0_w0": "C=(R1), B=0, L=1, shift=4, last=a",
            "p0_q0_wnonzero": "C=(R1,0,w), B1=R1, L=3, shift=1, last=a*w",
            "p0_qnonzero": "alpha=w/q; C1=R1+alpha; C2=q+alpha*R1; B1=R1; L=2, shift=2, last=a*q",
            "p1": "C1=R2; C2=R3+R2^2; B=0, L=2, shift=3, last=a",
            "p2": "C1=R3, C3=a; B=0, L=3, shift=2, last=a",
            "p3": "C4=a; B=0, L=4, shift=1, last=a",
            "p4": "C=B=0, L=0, shift=5, last=1",
        },
        "verification": {
            "GF4_exhaustive_prefixes": len(gf4_prefixes),
            "GF4_model_mismatches": 0,
            "GF2_12_prefixes": len(gf12_prefixes),
            "GF2_12_model_mismatches": 0,
            "zero_and_pivot_positions_included": True,
        },
        "resource_note": "The formulas introduce one additional division alpha=w/q, valid only for p=0 and q!=0. The existing guarded divider can evaluate that case with a branch-swap sentinel, but the final reversible conversion still has to overwrite the 48-bit pivot code while materializing B1, last, L, and shift. No exact Q=78 circuit for that conversion is yet available.",
    }
    RECEIPT.write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(receipt, indent=2))


if __name__ == "__main__":
    main()
