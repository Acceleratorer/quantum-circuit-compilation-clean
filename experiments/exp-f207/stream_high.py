"""Encode low monomials on high wires between high-product checkpoints."""

import sys
from importlib import import_module
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
c = import_module("experiments.exp-f201.build")
HIGH = c.HIGH
bits = c.bits
LOW = [0, 1, 2, 46, 128, 129, 130]
TABLE = dict(zip(LOW, [170, 204, 240, 136, 160, 192, 128]))


def events(rows, gates, windows, snaps):
    result = []
    j = 0
    uses = {}
    for group in c.blocks(rows)[1:-1]:
        for h, _, _ in group:
            at = max(t for t in snaps if t < gates[h][0])
            forms = [c.expr(TABLE, c.low(v)) for v in gates[h][1:3]]
            uses.setdefault(at, []).append(("out", windows[h][at], h, forms))
    for l, row in enumerate(rows):
        if l <= min(snaps):
            j += row.startswith("CCX ")
            continue
        if l > max(snaps):
            break
        op, *args = row.split()
        if op not in ("CCX", "HMR", "CX"):
            continue
        ids = [int(x[1:]) for x in args]
        if op == "CCX":
            if ids[2] >= 47:
                result.append(("high", ids, j))
                result.extend(uses.get(l, []))
            j += 1
        if op == "CX" and all(i in HIGH for i in ids):
            result.append(("cx", ids))
        if op == "HMR":
            result.append(("reset", ids))
    return result


def solve(ops):
    q = {i: 1 << i for i in HIGH}
    basis = {}
    for op, ids, *args in ops:
        if op == "cx":
            q[ids[1]] ^= q[ids[0]]
            continue
        if op == "out":
            constraints = []
            for u, low in zip(ids, args[1]):
                x = 0
                for i in bits(u):
                    x ^= q[i]
                constraints.append((x, low >> 128))
        elif op in ("high", "clean"):
            constraints = [(q[i], 0) for i in ids]
        else:
            constraints = []
        for row, rhs in constraints:
            if c.p.insert(basis, row, rhs):
                return None
        if op == "reset":
            q[ids[0]] = 0
    masks = {}
    for k, (row, rhs) in sorted(basis.items()):
        for i in bits(row ^ (1 << (k - 1))):
            rhs ^= masks.get(i, 0)
        masks[k - 1] = rhs
    return {i: masks.get(i, 0) for i in HIGH}


def partition(ops):
    cuts = sorted(
        {0, len(ops)}
        | {v for i, op in enumerate(ops) if op[0] == "out" for v in (i, i + 1)}
    )
    start = 0
    blocks = []
    while start < len(ops):
        winner = None
        for stop in cuts:
            if stop <= start:
                continue
            mask = solve(ops[start:stop])
            if mask is None:
                break
            winner = stop, mask
        assert winner is not None
        stop, mask = winner
        blocks.append((ops[start:stop], mask))
        start = stop
    return blocks


if __name__ == "__main__":
    for k, r in enumerate(c.p.m.load()):
        if k not in (1, 5, 7, 11):
            continue
        g, o, w, s = c.schedule(r)
        ops = events(r, g, w, s)
        print(
            k,
            len(ops),
            [sum(x[0] == "out" for x in block) for block, mask in partition(ops)],
        )
