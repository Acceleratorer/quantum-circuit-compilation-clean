"""Select a basis of omitted masks and solve each batch independently."""

import random
import sys
from importlib import import_module
from itertools import combinations
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
compiler = import_module("experiments.exp-f205.build")
from encode import CACHE, bits, p, solve


def reorder(g, out, indices):
    order = [j for j in range(82) if j not in indices] + list(indices)
    assert sorted(order) == list(range(82))

    def rename(x):
        return (x & ~(255 << 121)) | sum(
            ((x >> (47 + j)) & 1) << (47 + i) for i, j in enumerate(order[74:], 74)
        )

    assert all(max(a, b) < 1 << 121 for _, a, b, t in g[:82])
    return [g[j] for j in order] + [
        (l, rename(a), rename(b), t) for l, a, b, t in g[82:]
    ], [rename(x) for x in out]


def batch(items, required, mask, limit, allowed=CACHE):
    basis = {}

    def add(v):
        x = v & allowed
        rhs = v >> 124
        if rhs & ~mask:
            return False
        while x:
            k = x.bit_length()
            if k not in basis:
                basis[k] = (x, rhs)
                return k
            row, r = basis[k]
            x ^= row
            rhs ^= r
        return not rhs

    for x in required:
        assert add(x)
    selected = []
    left = []
    for item in items:
        _j, a, b = item
        if len(selected) >= limit:
            left.append(item)
            continue
        key = add(a)
        if key and add(b):
            selected.append(item)
        else:
            if type(key) is int:
                del basis[key]
            left.append(item)
    return selected, left


def fit(groups, required, start):
    constraints = [
        required + [x for j, a, b in group for x in (a, b)] for group in groups
    ]
    constraints[-1] += [1 << i for i in bits(CACHE) if i < start]
    maps = [solve(c) for c in constraints]
    assert all(x is not None for x in maps)
    for i in range(1, len(groups)):
        for t in range(5):
            if maps[i][t] == maps[i - 1][t]:
                continue
            if all(
                (v & maps[i - 1][t]).bit_count() % 2 == (v >> (124 + t) & 1)
                for v in constraints[i]
            ):
                maps[i][t] = maps[i - 1][t]
    score = sum(
        a != b for prev, cur in zip([[0] * 5] + maps, maps) for a, b in zip(prev, cur)
    )
    return score, maps


def repair_order(state, current, start):
    # Add a wire only when its phase is expressible on the preceding wires.
    # Reverse this order to measure. A stalled branch is infeasible here.
    state = state.copy()
    left = list(range(start, 124))
    for i in left:
        for t, mask in enumerate(current):
            if mask >> i & 1:
                state[i] ^= state[124 + t]
    live = [*range(11), *p.signs, *range(47, start)]
    pairs = [(46, 46)]
    basis = {p.m.N: (p.m.MASK, 1)}

    def extend(i, previous):
        for j in previous:
            p.insert(basis, state[i] & state[j], 1 << len(pairs))
            pairs.append((i, j))

    for t, i in enumerate(live):
        extend(i, live[: t + 1])
    repairs = []
    while left:
        for i in left:
            phase = p.insert(basis.copy(), state[i])
            if phase is not None:
                repairs.append((i, [pairs[j] for j in bits(phase)]))
                live.append(i)
                extend(i, live)
                left.remove(i)
                break
        else:
            return None
    return repairs[::-1]


def cleanup(lines, stack, wires, state, current, start):
    repairs = repair_order(state, current, start)
    assert repairs is not None
    for i, terms in repairs:
        stack.pop()
        lines.append(f"HMR q{wires[i]} b0")
        for a, b in terms:
            if a == b == 46:
                gate = "NEG"
            else:
                gate = f"Z q{wires[a]}" if a == b else f"CZ q{wires[a]} q{wires[b]}"
            lines.append(gate + " if b0")


def search(g, out, seed):
    rng = random.Random(seed)
    best = None
    _, truth = p.evaluate(g, out, 82)
    for indices in combinations(range(74, 82), 5):
        gates, _outputs = reorder(g, out, indices)
        state = (
            truth[:121]
            + [truth[j + 47] for j in range(74, 82) if j not in indices]
            + [truth[j + 47] for j in indices]
        )
        required = [p.substitute(v) for _, a, b, t in gates[77:82] for v in (a, b)]
        items = [
            (j, p.substitute(a), p.substitute(b))
            for j, (_, a, b, t) in enumerate(gates[82:], 82)
        ]
        free, rest = batch(items, required, 0, 200)
        masks = sorted(
            range(1, 32),
            key=lambda m: (
                m.bit_count(),
                -sum(not ((a | b) >> 124) & ~m for j, a, b in rest),
            ),
        )
        for m in masks:
            if best and 15 + m.bit_count() >= best[0]:
                break
            n = sum(not ((a | b) >> 124) & ~m for j, a, b in rest)
            if n < len(rest) - 91:
                continue
            for trial in range(4):
                rng.shuffle(rest)
                first, left = batch(rest, required, m, 40)
                second, left = batch(left, required, 31, 40)
                third, left = batch(left, required, 31, 40)
                if len(left) > 15:
                    continue
                for start in [110, 105, 97, 93]:
                    tail, miss = batch(
                        left, required, 31, 20, CACHE & ~((1 << start) - 1)
                    )
                    if miss:
                        continue
                    groups = [free, first, second, third, tail]
                    score, maps = fit(groups, required, start)
                    if not best or score < best[0]:
                        if repair_order(state, maps[-1], start) is None:
                            continue
                        best = score, groups, maps, start, indices
                    break
    return best


if __name__ == "__main__":
    for k, r in enumerate(p.m.load()):
        if k == 0 or sum(s.startswith("CCX") for s in r) > 220:
            continue
        g, o = p.parse(r)
        result = search(g, o, 206 + k)
        print(
            k, result and (result[0], list(map(len, result[1])), result[3:]), flush=True
        )
