"""Borrow address wires between batches and restore before measurement."""
from importlib import import_module
from pathlib import Path
import sys
import random

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
a = import_module("experiments.exp-f206.align")
p = a.p
from encode import solve


def change_basis(g, out, active):
    pivot = active[0]
    gates = g.copy()
    # Each other product receives the pivot product in its own definition.
    # This leaves the pivot coefficient equal to the requested parity.
    _, x, y, _ = g[77 + pivot]
    others = active[1:]
    for i in others:
        line, u, v, target = gates[77 + i]
        assert v == y
        gates[77 + i] = (line, u ^ x, v, target)
    mask = sum(1 << (124 + i) for i in others)

    def convert(value):
        return value ^ (((value & mask).bit_count() % 2) << (124 + pivot))

    gates[82:] = [(line, convert(u), convert(v), t) for line, u, v, t in g[82:]]
    return gates, [convert(v) for v in out]


def plan(g, out, k):
    rng = random.Random(228 + k)
    # Choose a parity that vanishes on both operands of many outputs.
    indices = tuple(range(77, 82))
    masks = [(u >> 124, v >> 124) for _, u, v, _ in g[82:]]

    def capacity(m):
        return sum(not ((x & m).bit_count() % 2 or (y & m).bit_count() % 2)
                   for x, y in masks)

    for m in sorted(range(1, 32), key=capacity, reverse=True):
        active = list(a.bits(m))
        if len({g[77 + i][2] for i in active}) != 1:
            continue
        pivot = active[0]
        gates, outputs = change_basis(g, out, active)
        required = [p.substitute(v) for _, x, y, _ in gates[77:82] for v in (x, y)]
        items = [(j, p.substitute(x), p.substitute(y))
                 for j, (_, x, y, _) in enumerate(gates[82:], 82)]
        free, rest = a.batch(items, required, 0, 200)
        allowed = a.CACHE | 2047
        for _ in range(12):
            rng.shuffle(rest)
            first, left = a.batch(rest, required, 31 ^ (1 << pivot), 45, allowed)
            if len(left) > 90:
                break
            mid, left = a.batch(left, required, 31, 45, allowed)
            last, miss = a.batch(left, required, 31, 45, allowed)
            if miss:
                continue
            groups = [free, first, mid, last]
            maps = [solve(required + [v for _, x, y in group for v in (x, y)], allowed)
                    for group in groups]
            cost = sum(x != y for prev, cur in zip([[0]*5] + maps, maps + [[0]*5])
                       for x, y in zip(prev, cur))
            return cost, groups, maps, None, {"parsed": (gates, outputs)}, {"omitted": indices, "basis_mask": m}
    return import_module("experiments.exp-f206.build").plan(g, out, k)


if __name__ == "__main__":
    a.compiler.main(HERE, "exp-f227", plan)
