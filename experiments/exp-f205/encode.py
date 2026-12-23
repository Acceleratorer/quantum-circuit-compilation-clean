import sys
from importlib import import_module
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
p = import_module("experiments.exp-f197.build")
bits = p.base.set_bits
CACHE = sum(1 << i for i in [*p.signs, *range(47, 124)])


def solve(rows, allowed=CACHE):
    basis = {}
    for row in rows:
        result = p.insert(basis, row & allowed, row >> 124)
        if result:
            return None
    result = {}
    for k, (row, m) in sorted(basis.items()):
        for j in bits(row ^ (1 << (k - 1))):
            m ^= result.get(j, 0)
        result[k - 1] = m
    return [sum(1 << j for j, m in result.items() if m >> i & 1) for i in range(5)]


def plan(g, order):
    controls = [(p.substitute(a), p.substitute(b)) for _, a, b, t in g[77:82]]
    required = [v for pair in controls for v in pair]
    items = [
        (j, p.substitute(a), p.substitute(b))
        for j, (_, a, b, t) in enumerate(g[82:], 82)
    ]
    groups = []
    maps = []
    old = [0] * 5
    for active in order:
        take = []
        rows = required.copy()

        def fit(rows, old=old, active=active):
            adjusted = []
            for v in rows:
                for i, x in enumerate(old):
                    if (v & x).bit_count() % 2:
                        v ^= 1 << (124 + i)
                if (v >> 124) & ~active:
                    return None
                adjusted.append(v)
            return solve(adjusted)

        remaining = []
        for item in items:
            test = rows + list(item[1:])
            if fit(test) is not None:
                rows = test
                take.append(item)
            else:
                remaining.append(item)
        if take:
            change = fit(rows)
            old = [a ^ b for a, b in zip(old, change)]
            groups.append(take)
            maps.append(old)
        items = remaining
    if items:
        return None
    return groups, maps


def cost(maps):
    return sum(
        a != b
        for old, new in zip([[0] * 5] + maps, maps + [[0] * 5])
        for a, b in zip(old, new)
    )


def search(g):
    best = None
    for active in sorted(range(32), key=int.bit_count):
        if best and active.bit_count() + 20 >= best[0]:
            continue
        result = plan(g, [0, active, 31, 31, 31])
        if result:
            groups, maps = result
            score = cost(maps)
            if not best or score < best[0]:
                best = score, groups, maps
    score, groups, maps = best
    # The small partial batch can be placed last. Constrain its encoding
    # to a suffix whose measured values have quadratic phase repairs.
    partial = groups[1]
    required = [p.substitute(v) for _, a, b, t in g[77:82] for v in (a, b)]
    rows = required + [v for _, a, b in partial for v in (a, b)]
    for start in range(113, 109, -1):
        candidate = solve(rows + [1 << j for j in bits(CACHE) if j < start])
        if candidate is not None:
            final = [maps[0], *maps[2:], candidate]
            score = cost(final) - sum(bool(x) for x in candidate)
            return score, [groups[0], *groups[2:], partial], final, start
    return score, groups, maps, None


if __name__ == "__main__":
    for k, r in enumerate(p.m.load()):
        if k == 0 or sum(s.startswith("CCX") for s in r) > 220:
            continue
        g, o = p.parse(r)
        score, groups, maps, start = search(g)
        print(k, score, start, [len(group) for group in groups], flush=True)
