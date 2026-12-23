"""Measure linear combinations whose signs are quadratic on surviving wires."""
from importlib import import_module
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
base = import_module("experiments.exp-f228.build")
p, a = base.p, base.a
bits = a.bits


def schedule(state, masks):
    if any(m & 2047 for m in masks):
        return None
    q = state.copy()
    scratch = [*p.signs, *range(47, 124)]
    for t, mask in enumerate(masks):
        for i in bits(mask):
            q[i] ^= state[124 + t]
    live = list(range(11))
    pairs = [(46, 46)]
    basis = {p.m.N: (p.m.MASK, 1)}

    def extend(i, others):
        for j in others:
            p.insert(basis, q[i] & q[j], 1 << len(pairs))
            pairs.append((i, j))

    for i in live:
        extend(i, live[:i+1])
    steps = []
    # Low bits encode correction terms. Higher bits track scratch combinations.
    offset = 1 + (len(live) + len(scratch)) * (len(live) + len(scratch) + 1) // 2
    while scratch:
        trial = basis.copy()
        for pivot in scratch:
            result = p.insert(trial, q[pivot], 1 << (offset + pivot))
            if result is not None:
                break
        else:
            return None
        controls = list(bits((result >> offset) ^ (1 << pivot)))
        for j in controls:
            q[pivot] ^= q[j]
        steps.append((pivot, controls, [pairs[j] for j in bits(result & ((1 << offset)-1))]))
        scratch.remove(pivot)
        live.append(pivot)
        extend(pivot, live)
    return steps


def cleanup(lines, stack, wires, state, current, start):
    steps = schedule(state, current)
    assert steps is not None and len(stack) == len(steps)
    for pivot, controls, _ in steps:
        for j in controls:
            lines.append(f"CX q{wires[j]} q{wires[pivot]}")
    for pivot, _, terms in reversed(steps):
        stack.pop()
        lines.append(f"HMR q{wires[pivot]} b0")
        for i, j in terms:
            if i == j == 46:
                gate = "NEG"
            else:
                gate = f"Z q{wires[i]}" if i == j else f"CZ q{wires[i]} q{wires[j]}"
            lines.append(gate + " if b0")


def plan(g, out, k):
    import random
    rng = random.Random(229 + k)
    original = base.plan(g, out, k)
    _, groups, maps, _, extra, metadata = original
    gates, outputs = extra["parsed"]
    _, state = p.evaluate(gates, outputs, 82)
    required = [p.substitute(v) for _, x, y, _ in gates[77:82] for v in (x, y)]
    items = groups[2] + groups[3]
    best = original
    for trial in range(120):
        rng.shuffle(items)
        mid, last = a.batch(items, required, 31, 45, a.CACHE | 2047)
        def fit(group, allowed):
            return base.solve(required + [v for _, x, y in group for v in (x, y)], allowed)
        end = fit(last, a.CACHE)
        if end is None:
            continue
        transition = fit(mid, a.CACHE | 2047)
        for keep in sorted(range(1, 32), key=int.bit_count, reverse=True):
            if 19 - keep.bit_count() >= best[0]:
                break
            terminal = [m if keep >> i & 1 else 0 for i, m in enumerate(end)]
            steps = schedule(state, terminal)
            if steps is None:
                continue
            targets = maps[:2] + [transition, end, terminal]
            cost = sum(x != y for prev, cur in zip([[0]*5] + targets, targets)
                       for x, y in zip(prev, cur))
            best = (cost, groups[:2] + [mid, last, []], targets, 47,
                    {**extra, "cleanup": cleanup},
                    {**metadata, "trial": trial, "keep": keep,
                     "basis_cx": sum(len(v) for _, v, _ in steps)})
            if cost <= 14:
                return best
            break
    return best


if __name__ == "__main__":
    a.compiler.main(HERE, "exp-f228", plan)
