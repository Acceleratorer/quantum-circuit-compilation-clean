"""Compile address-only output products with scheduled low encodings."""

import json
import sys
from importlib import import_module
from pathlib import Path

import kickmix as km

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from stream import HIGH, HIGH_MASK, blocks, low, network, optimize, route, schedule

old = import_module("experiments.exp-f200.build")
prior, p, base = old.prior, old.p, old.base
bits = base.set_bits
LOW = [0, 1, 2, 46]
START = [170, 204, 240, 136]


def expr(values, target):
    basis = {}
    for i, x in values.items():
        p.insert(basis, x, 1 << i)
    res = p.insert(basis, target)
    assert res is not None
    return res


def transform(lines, values, desired):
    """Install an ordered basis on the same physical wires."""
    for i, (wire, target) in enumerate(desired.items()):
        mask = expr(values, target)
        if not mask >> wire & 1:
            other = next(j for j in list(desired)[i + 1 :] if mask >> j & 1)
            for u, v in [(wire, other), (other, wire), (wire, other)]:
                lines.append(f"CX q{u} q{v}")
                values[v] ^= values[u]
            mask = expr(values, target)
        for j in bits(mask ^ (1 << wire)):
            lines.append(f"CX q{j} q{wire}")
            values[wire] ^= values[j]
    assert all(values[i] == v for i, v in desired.items())


def controls(a, b):
    # exp-f197 reserves index 46 for the constant. Remap physical q46.
    def remap(x):
        return x ^ ((1 << 46) | (1 << 128) if x >> 46 & 1 else 0)

    return p.controls(remap(a), remap(b), {**{i: i for i in range(128)}, 128: 46})


def emit(lines, u, v, mask):
    assert u and v and u != v
    fan, x, y = controls(u, v)
    lines.extend(fan)
    p.fanout(lines, mask, f"CCX q{x} q{y}")
    lines.extend(fan[::-1])


def move(lines, values, i, j):
    states, adj, _, _ = network()
    a, b, z = adj[i][j]
    c = next(x for x in states[i] if x in states[j] and x not in [0, a, b, a ^ b])
    transform(lines, values, dict(zip(LOW, [a, b, c, z])))
    lines.append("CCX q0 q1 q46")
    values[46] ^= a & b


def high_truth(gates):
    v = (
        [0] * 3
        + [sum((i >> j & 1) << i for i in range(153)) for j in range(8)]
        + [0] * 37
    )

    def val(x):
        z = 0
        for i in bits(x):
            z ^= v[i]
        return z

    for _, a, b, t in gates[1:]:
        v.append((val(a) & val(b)) if t >= 47 else 0)
    return val


def erase(lines, q, drop, core, val):
    basis = {}
    pairs = []
    for a in core:
        for b in core:
            if a > b:
                continue
            p.insert(basis, val(q[a]) & val(q[b]), 1 << len(pairs))
            pairs.append((a, b))
        if len(basis) == 152:
            break
    for i in drop:
        mask = p.insert(basis, val(q[i]))
        assert mask is not None
        lines.append(f"HMR q{i} b0")
        for j in bits(mask):
            a, b = pairs[j]
            gate = f"Z q{a}" if a == b else f"CZ q{a} q{b}"
            lines.append(gate + " if b0")
        q[i] = 0


def compact(lines, q, targets, order, first, val):
    # Keep every required control and the untouched suffix of the cleanup.
    if first:
        drop = [47, 48, 49]
    else:
        drop = order[:20]
    core = [i for i in HIGH if i not in drop]
    if first:
        # Exchange three independent products for three unneeded coordinates.
        basis = {}
        kept = []
        for x in [*(1 << i for i in range(3, 11)), *targets]:
            if p.insert(basis, x) is None:
                kept.append(x)
        for i in drop:
            assert p.insert(basis, q[i]) is None
        for i in HIGH:
            if p.insert(basis, q[i]) is None:
                kept.append(q[i])
        saved = q.copy()
        transform(
            lines, q, dict(zip(core + drop, kept + [q[i] for i in drop], strict=True))
        )
        erase(lines, q, drop, core, val)
        return drop, saved
    basis = {}
    for i in core:
        p.insert(basis, q[i])
    kept = []
    for x in targets:
        if p.insert(basis, x) is None:
            kept.append(x)
    assert len(kept) <= len(drop) - 3
    extra = []
    for i in drop:
        if p.insert(basis, q[i]) is None:
            extra.append(q[i])
    transform(lines, q, dict(zip(drop, kept + extra, strict=True)))
    free = drop[len(kept) :]
    erase(lines, q, free, core, val)
    return free, drop[: len(kept)]


def linear_outputs(lines, out, idx, wire):
    for j, v in enumerate(out):
        if v >> idx & 1:
            lines.append(f"CX q{wire} q{11 + j}")


def rebuild(rows, planner=None, *, middle=None, encode_first=False):
    gates, out, windows, snaps = schedule(rows)
    groups = blocks(rows)
    val = high_truth(gates)
    lines = rows[:52]
    for i in range(3, 11):
        linear_outputs(lines, out, i, i)
    residual = [low(x) for x in out]
    for j, v in enumerate(out):
        if v >> 46 & 1:
            lines.append(f"X q{11 + j}")

    def mask(j):
        return sum((v >> (47 + j) & 1) << i for i, v in enumerate(out))

    def batch(group, first, at, order):
        q = {i: snaps[at][i] for i in HIGH}
        targets = [v & HIGH_MASK for j, _, _ in group for v in gates[j][1:3]]
        free, restore = compact(lines, q, targets, order, first, val)
        a, b, c = free[:3]
        forms = {0: 170, 1: 204, 2: 240, 46: 136, a: 160, b: 192, c: 128}
        cleanup = []
        for x, y, t in [(0, 2, a), (1, 2, b), (46, 2, c)]:
            lines.append(f"CCX q{x} q{y} q{t}")
            cleanup.append([f"HMR q{t} b0", f"CZ q{x} q{y} if b0"])
        for j, u, v in group:
            _, x, y, _ = gates[j]
            emit(
                lines,
                expr(q, x & HIGH_MASK) ^ expr(forms, u),
                expr(q, y & HIGH_MASK) ^ expr(forms, v),
                mask(j),
            )
        if not first:
            for j, x in enumerate(residual):
                for i in bits(expr(forms, x)):
                    lines.append(f"CX q{i} q{11 + j}")
        for seq in cleanup[::-1]:
            lines.extend(seq)
        if first:
            for i in free:
                _, x, y, _ = gates[i - 46]
                fan, u, v = controls(expr(q, x), expr(q, y))
                lines.extend(fan + [f"CCX q{u} q{v} q{i}"] + fan[::-1])
                q[i] = restore[i]
            transform(lines, q, restore)
        else:
            erase(lines, q, restore, [i for i in HIGH if i not in order[:20]], val)

    # Stream only the middle blocks. Both end blocks have enough free wires.
    path = (
        iter(())
        if middle
        else iter(
            optimize(route(groups[1:-1])) if planner is None else planner(groups[1:-1])
        )
    )
    forms = dict(zip(LOW, START))
    lines.append("CCX q0 q1 q46")
    mid = {max(l for l in snaps if l < gates[group[0][0]][0]) for group in groups[1:-1]}
    j = 0
    for at, row in enumerate(rows):
        if row.startswith(("REGISTER", "APPEND", "X ")):
            continue
        op, *args = row.split()
        if op == "CX":
            if all(int(x[1:]) in HIGH for x in args):
                lines.append(row)
        elif op == "CCX":
            t = gates[j][-1]
            if t >= 47:
                lines.append(row)
                linear_outputs(lines, out, 47 + j, t)
            j += 1
        elif op in ["HMR", "CZ", "Z"]:
            lines.append(row)
        else:
            raise ValueError(row)
        if at == min(snaps):
            if not encode_first:
                batch(groups[0], True, at, [])
            if middle:
                if middle(lines, rows, gates, out, windows, snaps, mask):
                    return km.Circuit("\n".join(lines))
                at = max(snaps)
                break
        if at in mid:
            for step in path:
                if step[0] == "end":
                    break
                if step[0] == "move":
                    move(lines, forms, *step[1:])
                    continue
                h, a, b, side = step[1]
                u, v = windows[h][at]
                if isinstance(side, tuple):
                    # Two independent high combinations. The first emitted
                    # product carries their product, up to linear terms.
                    x, y, linear, correction = side
                    select = (0, u, v, u ^ v)
                    for i in bits(mask(h)):
                        residual[i] ^= correction
                        for w in bits(select[linear]):
                            lines.append(f"CX q{w} q{11 + i}")
                    u, v = select[x], select[y]
                # Split (u+a)(v+b) into (u+a)v, ub and the low correction ab.
                if side == "right":
                    v = 0
                if side == "left":
                    for i in bits(mask(h)):
                        residual[i] ^= a & low(gates[h][2])
                emit(lines, u ^ expr(forms, a), v ^ expr(forms, b), mask(h))
        if at == max(snaps):
            for step in path:
                assert step[0] == "move"
                move(lines, forms, *step[1:])
            transform(lines, forms, dict(zip(LOW, START)))
            break
    # Complete the high-only linear transformation before final cleanup.
    start = next(i for i in range(at + 1, len(rows)) if rows[i].startswith("HMR"))
    q = snaps[at]
    for row in rows[at + 1 : start]:
        if row.startswith("CX "):
            _, x, y = row.split()
            x, y = int(x[1:]), int(y[1:])
            if x in HIGH and y in HIGH:
                q[y] ^= q[x]
                lines.append(row)
    order = [int(s.split()[1][1:]) for s in rows[start:] if s.startswith("HMR")][:-1]
    batch(groups[-1], False, at, order)
    lines.extend(["HMR q46 b0", "CZ q0 q1 if b0"])
    tail = rows[start:]
    i = next(i for i, s in enumerate(tail) if s.startswith(f"HMR q{order[20]} "))
    for row in tail[i:]:
        if row.startswith("HMR q46 "):
            break
        lines.append(row)
    return km.Circuit("\n".join(lines))


def main(here=HERE, planner=None):
    sources = iter(enumerate(prior.m.load()))
    proofs = []

    def build(values):
        k, rows = next(sources)
        if k == 0:
            c = km.Circuit("\n".join(rows))
        elif sum(row.startswith("CCX ") for row in rows) < 220:
            c = old.rebuild(rows)
        else:
            c = rebuild(rows, planner)
        expected = [
            sum((x >> j & 1) << i for i, x in enumerate(values)) for j in range(35)
        ]
        hmr = prior.certify(str(c).splitlines(), expected)
        proofs.append(
            {"loader": k, "hmr": hmr, "addresses": prior.m.N, "symbolic_word_bits": 35}
        )
        return c

    base.verify_family(build, here / "out/dfthcsos", here / "checks.json")
    (here / "proofs.json").write_text(json.dumps(proofs, indent=2) + "\n")


if __name__ == "__main__":
    main()
