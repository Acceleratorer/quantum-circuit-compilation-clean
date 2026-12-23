"""Shortest path over low encodings and ordered product factorizations."""

import sys
from importlib import import_module
from itertools import permutations
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
compiler = import_module("experiments.exp-f201.build")
from stream import network, optimize, route, valid


def alternatives(j, a, b):
    if len(valid(a, b)):
        yield [(j, a, b, "both")]
    if not a or not b or a == b:
        return
    # For low basis (c,d), the desired mixed part is c*Y+d*X.
    # X*Y is u*v plus a linear overlap because X,Y are independent.
    for c, d in permutations((a, b, a ^ b), 2):
        x = (a in (d, c ^ d)) * 2 + (b in (d, c ^ d))
        y = (a in (c, c ^ d)) * 2 + (b in (c, c ^ d))
        assert x and y and x != y
        yield [(j, c, 0, (x, y, x & y, a & b)), (j, 0, d, (x, 0, 0, 0))]


def advance(dp, item):
    _, a, b, _ = item
    states = valid(a, b)
    ids, costs, paths = dp
    if not len(states):
        return None
    dist = network()[2]
    table = costs[:, None] + dist[np.ix_(ids, states)]
    prev = table.argmin(axis=0)
    return states, table.min(axis=0) + 1, [(paths[i], item) for i in prev]


def merge(options):
    best = {}
    for ids, cost, paths in options:
        for i, c, path in zip(ids, cost, paths, strict=True):
            if i not in best or c < best[i][0]:
                best[i] = (c, path)
    threshold = min(c for c, _ in best.values()) + 4
    ids = [i for i, (c, _) in best.items() if c <= threshold]
    return np.array(ids), np.array([best[i][0] for i in ids]), [best[i][1] for i in ids]


def solve(groups):
    dp = np.array([0]), np.array([0]), [None]
    for group in groups:
        # Subset DP orders operations sharing a high snapshot.
        layers = {0: dp}
        for used in range(1, 1 << len(group)):
            options = []
            for i, term in enumerate(group):
                if used >> i & 1:
                    for seq in alternatives(*term):
                        opt = layers[used ^ (1 << i)]
                        for item in seq:
                            opt = advance(opt, item)
                            if opt is None:
                                break
                        if opt is not None:
                            options.append(opt)
            layers[used] = merge(options)
        ids, costs, paths = layers[(1 << len(group)) - 1]
        dp = ids, costs, [(path, None) for path in paths]
    ids, costs, paths = dp
    totals = costs + network()[2][ids, 0]
    path = paths[totals.argmin()]
    sequence = []
    while path:
        path, item = path
        sequence.append(("emit", item) if item else ("end",))
    best = optimize(sequence[::-1])
    assert len(best) - len(groups) == totals.min()
    baseline = optimize(route(groups))
    print("middle", len(baseline) - len(groups), len(best) - len(groups), flush=True)
    return min((best, baseline), key=len)


if __name__ == "__main__":
    compiler.main(HERE, solve)
