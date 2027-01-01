"""Check a block identity across arbitrary BM growth histories."""
from collections import Counter
import itertools
import json

from block import OUT, bm, field, discrepancy
from shared import fixtures


def check(row, gf, stats):
    states = bm.bm_prefix_states(row, gf)
    for m in range(len(row)-1):
        j = states[m].linear_complexity
        length = states[m+1].linear_complexity
        if j == length:
            continue
        n = min(length-j, len(row)-m-1)
        c = states[m].c_coefficients
        pivot = states[m+1].last_discrepancy
        inv = gf.inv(pivot)
        h, f = [1], [1]
        for t in range(1, n+1):
            v = row[m+t]
            for i, x in enumerate(c, 1):
                v ^= gf.mul(gf.mul(x, x), row[m+t-2*i])
            h.append(gf.mul(v, inv))
            y = 0
            for i in range(1, t+1):
                y ^= gf.mul(h[i], f[t-i])
            f.append(y)
            direct = discrepancy(row, m+t, states[m+t].c_coefficients, gf)
            if j == 0 and t == length:
                y ^= pivot  # initial growth already wrote pivot*x^length
            if gf.mul(y, pivot) != direct:
                raise ValueError((m, j, t, row))
        stats[n] += 1


if __name__ == "__main__":
    gf4 = bm.GF2Field(2, 7)
    small, full = Counter(), Counter()
    for row in itertools.product(range(4), repeat=8):
        check(row, gf4, small)
    for _, _, row in fixtures():
        check(row, field, full)
    report = dict(gf4_blocks=small, gf4096_blocks=full, discrepancy_errors=0)
    print(report)
    (OUT / "general.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
