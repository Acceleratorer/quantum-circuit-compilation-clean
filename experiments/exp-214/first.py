"""Screen first transvections against all forced routing equalities."""
import sys
from pathlib import Path
import itertools
import json
import numpy as np
from scipy.optimize import milp, LinearConstraint

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "exp-213"))
from switch_bounds import routing_data, transform


def dependencies(rows):
    dep = []
    pivots = {}
    for i, x in enumerate(rows):
        y = 1 << i
        while x:
            k = x.bit_length()
            if k not in pivots:
                pivots[k] = x, y
                break
            a, b = pivots[k]
            x ^= a
            y ^= b
        if not x:
            dep.append(y)
    return dep, pivots


def combine(rows, x):
    y = 0
    while x:
        bit = x & -x
        y ^= rows[bit.bit_length()-1]
        x ^= bit
    return y


def null(rows):
    _, pivots = dependencies(rows)
    for j in range(1, 21):
        if j in pivots:
            continue
        x = 1 << (j-1)
        for k in sorted(pivots):
            if (x & pivots[k][0]).bit_count() % 2:
                x |= 1 << (k-1)
        yield x


def solve(pivots, x):
    y = 0
    while x:
        a, b = pivots[x.bit_length()]
        x ^= a
        y ^= b
    return y


def count_first(edges):
    vs = list(null(k for K, _, _, _ in edges for k in K))
    us = list(null(k for _, F, _, _ in edges for k in F))
    if not vs or not us:
        return 0
    # Each parity constraint on u is linear in v. Tabulate it on a basis.
    columns = []
    for v in vs:
        eq = [v] + [combine(A, solve(B, v)) for _, _, B, A in edges]
        columns.append([sum(((u & e).bit_count() % 2) << j
                            for j, e in enumerate(eq)) for u in us])
    target = (2 << len(edges)) - 2
    count = 0
    state = [0]*len(us)
    for i in range(1, 1 << len(vs)):
        delta = columns[(i & -i).bit_length()-1]
        state = [x ^ y for x, y in zip(state, delta)]
        _, pivots = dependencies(state)
        t = target
        while t and t.bit_length() in pivots:
            t ^= pivots[t.bit_length()][0]
        if not t:
            count += 1 << (len(us)-len(pivots))
    return count


def screen(patterns, gates, mask, budget):
    cuts = {0}
    for bit in range(28):
        c = sum(((x >> bit) & 1) << j for j, x in enumerate(patterns))
        cuts.update({x ^ c for x in cuts})
    cuts = sorted(cuts - {0})
    maps = [transform(p & mask, gates) for p in patterns]
    pairs = list(itertools.combinations(range(len(maps)), 2))
    matrix = np.array([[((c >> i) ^ (c >> j)) & 1 for c in cuts] for i, j in pairs])
    edges = []
    for i, j in pairs:
        diff = [x ^ y for x, y in zip(maps[i], maps[j])]
        dep, basis = dependencies(diff)
        edges.append((list(null(diff)), [combine(maps[i], x) for x in dep], basis, maps[i]))
    ranks = [len(e[2]) for e in edges]
    constraints = [LinearConstraint(matrix, ranks, np.inf),
                   LinearConstraint(np.ones(len(cuts)), budget, budget)]

    def maximum(row):
        fit = milp(-row, integrality=1, constraints=constraints, options={"mip_rel_gap": 0})
        assert fit.success and abs(fit.fun-fit.mip_dual_bound) < 1e-6
        return round(-fit.fun)

    tight = [j for j, r in enumerate(matrix) if maximum(r) == ranks[j]]
    allowed = [a for a, r in enumerate(np.eye(len(cuts))) if maximum(r)]
    counts = {cuts[a]: count_first([edges[j] for j in tight if matrix[j, a]]) for a in allowed}
    return dict(budget=budget, forced_pairs=[pairs[j] for j in tight], counts=counts,
                viable=sum(x > 0 for x in counts.values()), total=sum(counts.values()))


if __name__ == "__main__":
    data = routing_data(sys.argv[1])
    print(json.dumps([screen(*data, mask, budget) for mask, budget in
                      [(0xfffff00, 19), (0xfffffff, 27)]], indent=2))
