"""Classify nonunit degree jumps by the first nonzero residual coefficient."""
from collections import Counter
import itertools

from jacobi import OUT, bm, field, fixtures, json


def transform(row, gf):
    blocks = []
    tail = list(row)
    while any(tail):
        d = next(i for i, x in enumerate(tail, 1) if x)
        if 2*d > len(tail):
            return None
        a = tail[d-1]
        inv = gf.inv(a)
        h = [gf.mul(x, inv) for x in tail[d-1:]]
        reciprocal = [1]
        for t in range(1, len(h)):
            value = h[t]
            for i in range(1, t):
                value ^= gf.mul(h[i], reciprocal[t-i])
            reciprocal.append(value)
        blocks.append((d, a, reciprocal[:d+1]))
        tail = reciprocal[d+1:]
    den, num = [1], [0]
    for d, a, poly in reversed(blocks):
        result = [0]*(len(den)+d)
        for i, x in enumerate(poly):
            for j, y in enumerate(den):
                result[i+j] ^= gf.mul(x, y)
        for j, x in enumerate(num):
            if x:
                result[d+1+j] ^= x
        num = [0]*(d-1) + [gf.mul(a, x) for x in den]
        den = result
    return tuple(d for d, _, _ in blocks), den, num


def check(row, gf, counts):
    states = bm.bm_prefix_states(row, gf)
    length = states[-1].linear_complexity
    data = transform(row, gf)
    if data is None:
        if 2*length <= len(row):
            raise ValueError(("missed", row))
        counts["beyond_half"] += 1
        return
    degrees, den, num = data
    jumps = tuple(y.linear_complexity-x.linear_complexity for x, y in zip(states, states[1:])
                  if y.linear_complexity != x.linear_complexity)
    if jumps != degrees or len(den)-1 != length or tuple(bm._trim(den)[1:]) != states[-1].c_coefficients:
        raise ValueError(("denominator", row, degrees, jumps))
    for t in range(len(row)):
        v = 0
        for x, y in zip(den, reversed(row[:t+1])):
            v ^= gf.mul(x, y)
        if v != (num[t] if t < len(num) else 0):
            raise ValueError(("numerator", row, t))
    counts["unit" if all(d == 1 for d in degrees) else "mixed"] += 1


if __name__ == "__main__":
    small, large = Counter(), Counter()
    gf4 = bm.GF2Field(2, 7)
    for row in itertools.product(range(4), repeat=8):
        check(row, gf4, small)
    print(small, flush=True)
    for _, _, row in fixtures():
        check(row, field, large)
    print(large, flush=True)
    report = dict(gf4=small, gf4096=large, coefficient_errors=0)
    (OUT / "variable.json").write_text(json.dumps(report, indent=2) + "\n")
