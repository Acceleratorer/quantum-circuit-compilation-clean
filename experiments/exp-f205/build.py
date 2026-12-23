"""Implement a linear encoding of the five omitted products in existing wires."""

import hashlib
import json
import sys
from importlib import import_module
from pathlib import Path

import kickmix as km

sys.path.insert(0, str(Path(__file__).resolve().parent))
from encode import HERE, bits, p, search

certify = import_module("experiments.exp-f198.certify").certify


def update(lines, wires, a, b, change, mask):
    # Conjugating by the fan sends the correction to all targets. The
    # selected pivot disappears from both controls by orthogonality.
    other = list(bits(change))
    if not other:
        assert not mask
        return
    pivot = other.pop()
    assert (a & change).bit_count() % 2 == 0 and (b & change).bit_count() % 2 == 0
    fan = [f"CX q{wires[pivot]} q{wires[i]}" for i in other]
    fan.extend(f"CX q{wires[pivot]} q{11 + i}" for i in bits(mask))
    fan2, x, y = p.controls(a & ~(1 << pivot), b & ~(1 << pivot), wires)
    fan += fan2
    lines.extend(fan + [f"CCX q{x} q{y} q{wires[pivot]}"] + fan[::-1])


def erase_suffix(lines, stack, wires, state, current, start):

    basis = {}
    pairs = []
    for i in range(start, 124):
        value = state[i]
        for t, mask in enumerate(current):
            if mask >> i & 1:
                value ^= state[124 + t]
        state[i] = value
    repairs = {}
    for i in wires:
        if i >= start:
            repairs[i] = p.insert(basis, state[i])
            if repairs[i] is None:
                raise ValueError(f"Missing phase for wire {i}")
        for a in wires:
            if a > i:
                continue
            p.insert(basis, state[i] & state[a], 1 << len(pairs))
            pairs.append((i, a))
    for i in reversed(range(start, 124)):
        phase = repairs[i]
        if phase is None:
            raise ValueError(f"Missing phase for wire {i}")
        stack.pop()
        lines.append(f"HMR q{wires[i]} b0")
        for j in bits(phase):
            x, y = pairs[j]
            op = f"Z q{wires[x]}" if x == y else f"CZ q{wires[x]} q{wires[y]}"
            lines.append(op + " if b0")


def rebuild(rows, groups, maps, start, *, parsed=None, cleanup=erase_suffix):
    gates, out = p.parse(rows) if parsed is None else parsed
    outputs = [p.substitute(v) for v in out]

    def fanout(j):
        return sum((v >> j & 1) << i for i, v in enumerate(outputs))

    lines, stack = rows[:52], []
    wires = {i: i for i in range(11)}
    for idx, mask in zip(p.signs, [3, 5, 6, 9, 10]):
        x, y = bits(mask)
        wires[idx] = 46 + len(stack)
        p.product(lines, stack, 1 << x, 1 << y, wires[idx], wires)
    for j, (_, a, b, _) in enumerate(gates[:77]):
        wires[j + 47] = 46 + len(stack)
        p.product(lines, stack, p.substitute(a), p.substitute(b), wires[j + 47], wires)
    for j, val in enumerate(outputs):
        if val >> 46 & 1:
            lines.append(f"X q{11 + j}")
        for x in p.linear(val & ((1 << 124) - 1), wires):
            lines.append(f"CX q{x} q{11 + j}")
    current = [0] * 5
    pending = [fanout(i) for i in range(124, 129)]
    if start is None:
        groups = groups + [[]]
        maps = maps + [[0] * 5]
    for group, target in zip(groups, maps, strict=True):
        for i, (old, new) in enumerate(zip(current, target, strict=True)):
            if old == new:
                continue
            _, a, b, _ = gates[77 + i]
            update(
                lines, wires, p.substitute(a), p.substitute(b), old ^ new, pending[i]
            )
            pending[i] = 0
        current = target
        for j, a, b in group:
            for v in (a, b):
                assert v >> 124 == sum(
                    ((v & z).bit_count() % 2) << i for i, z in enumerate(current)
                )
            fan, x, y = p.controls(a & ((1 << 124) - 1), b & ((1 << 124) - 1), wires)
            lines.extend(fan)
            p.fanout(lines, fanout(47 + j), f"CCX q{x} q{y}")
            lines.extend(fan[::-1])
    assert not any(pending)
    if start is not None:
        _, state = p.evaluate(gates, out, 82)
        cleanup(lines, stack, wires, state, current, start)
    while stack:
        lines.extend(stack.pop())
    return km.Circuit("\n".join(lines))


def main(here=HERE, previous="exp-f204", planner=None):
    parent = here.parent / previous
    baseline = json.loads((parent / "checks.json").read_text())
    package = json.loads((parent / "package.json").read_text())["members"]
    family = iter(enumerate(p.m.load()))
    proofs = []
    plans = []

    def build(values):
        k, rows = next(family)
        c = None
        if k and sum(s.startswith("CCX ") for s in rows) < 220:
            gates, out = p.parse(rows)
            extra, metadata = {}, {}
            if planner:
                cost, groups, maps, start, extra, metadata = planner(gates, out, k)
            else:
                cost, groups, maps, start = search(gates)
            estimate = len(gates) + cost
            promoted = estimate < baseline[k]["ccx"]
            plans.append(
                {
                    "loader": k,
                    "baseline": baseline[k]["ccx"],
                    "estimate": estimate,
                    "transitions": cost,
                    "measured_suffix": start,
                    "groups": list(map(len, groups)),
                    "promoted": promoted,
                    **metadata,
                }
            )
            if promoted:
                c = rebuild(rows, groups, maps, start, **extra)
                assert c.operation_statistics().num_toffoli_like == estimate
        if c is None:
            spec = package[f"dfthcsos/angle_k_{k}.kmb"]
            path = HERE.parents[1] / spec["source"]
            assert (
                hashlib.sha256(path.read_bytes()).hexdigest() == spec["expected_sha256"]
            )
            c = km.Circuit.from_file(path, format="kmb")
        expected = [
            sum((x >> j & 1) << i for i, x in enumerate(values)) for j in range(35)
        ]
        hmr = certify(str(c).splitlines(), expected)
        proofs.append(
            {"loader": k, "hmr": hmr, "addresses": p.m.N, "symbolic_word_bits": 35}
        )
        return c

    p.base.verify_family(build, here / "out/dfthcsos", here / "checks.json")
    for name, data in [("proofs", proofs), ("plans", plans)]:
        (here / f"{name}.json").write_text(json.dumps(data, indent=2) + "\n")


if __name__ == "__main__":
    main()
