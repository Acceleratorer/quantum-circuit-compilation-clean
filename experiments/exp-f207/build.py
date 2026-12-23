"""Compile the middle schedule with three low products encoded across high wires."""

import hashlib
import json
import sys
from pathlib import Path

import kickmix as km

sys.path.insert(0, str(Path(__file__).resolve().parent))
from stream_high import HERE, HIGH, TABLE, bits, c, events, partition


def expand(x):
    return sum(255 << (8 * j) for j in bits(x))


def phase_repair(lines, q, target):
    basis = {}
    pairs = []
    # Try the low wires first. Their pair products span all low corrections.
    for i, x in q.items():
        for j, y in q.items():
            if i > j or not y or not x:
                continue
            c.p.insert(basis, x & y, 1 << len(pairs))
            pairs.append((i, j))
        result = c.p.insert(basis.copy(), target)
        if result is not None:
            for t in bits(result):
                a, b = pairs[t]
                gate = f"Z q{a}" if a == b else f"CZ q{a} q{b}"
                lines.append(gate + " if b0")
            return
    raise ValueError("No quadratic repair")


def middle(lines, rows, gates, out, windows, snaps, mask, *, prefix=(), suffix=(), finish=None, outputs=None, planner=partition):
    val = c.high_truth(gates)
    unit = sum(1 << (8 * i) for i in range(153))
    q = {i: x * unit for i, x in TABLE.items() if i < 128}
    q.update({i: expand(val(snaps[min(snaps)][i])) for i in HIGH})
    current = {i: 0 for i in HIGH}

    pending = dict(outputs or {})

    def switch(wanted):
        for j, (a, b) in enumerate([(0, 2), (1, 2), (46, 2)]):
            targets = [i for i in HIGH if (current[i] ^ wanted[i]) >> j & 1]
            if not targets:
                continue
            # Fan out each low product to the word only on its first use.
            extra = pending.pop(j, [])
            pivot, *others = targets
            fan = [f"CX q{pivot} q{i}" for i in others + extra]
            lines.extend(fan + [f"CCX q{a} q{b} q{pivot}"] + fan[::-1])
            for i in targets:
                q[i] ^= q[a] & q[b]
                current[i] ^= 1 << j
        assert current == wanted

    for block, wanted in planner([*prefix, *events(rows, gates, windows, snaps), *suffix]):
        switch(wanted)
        for op, ids, *args in block:
            if op == "cx":
                a, b = ids
                lines.append(f"CX q{a} q{b}")
                current[b] ^= current[a]
                q[b] ^= q[a]
            elif op == "clean":
                assert not any(current[i] for i in ids)
            elif op == "high":
                a, b, t = ids
                assert not (current[a] or current[b] or current[t] or q[t])
                lines.append(f"CCX q{a} q{b} q{t}")
                q[t] = q[a] & q[b]
                assert q[t] == expand(val(1 << (47 + args[0])))
                c.linear_outputs(lines, out, 47 + args[0], t)
            elif op == "reset":
                i = ids[0]
                target = q[i]
                current[i] = q[i] = 0
                lines.append(f"HMR q{i} b0")
                phase_repair(lines, q, target)
            elif op == "out":
                j, forms = args
                u, v = [
                    x ^ (y & ((1 << 128) - 1)) for x, y in zip(ids, forms, strict=True)
                ]
                c.emit(lines, u, v, mask(j))
            else:
                raise ValueError(op)
    assert not pending
    if finish:
        finish(lines, rows, snaps, q)
        return True
    switch({i: 0 for i in HIGH})
    assert all(q[i] == expand(val(snaps[max(snaps)][i])) for i in HIGH)


def main(here=HERE, compiler=middle, encode_first=False):
    parent = HERE.parent / "exp-f206"
    members = json.loads((parent / "package.json").read_text())["members"]
    family = iter(enumerate(c.p.m.load()))
    proofs = []

    def build(values):
        k, rows = next(family)
        if k in (1, 5, 7, 11):
            circuit = c.rebuild(rows, middle=compiler, encode_first=encode_first)
        else:
            spec = members[f"dfthcsos/angle_k_{k}.kmb"]
            path = HERE.parents[1] / spec["source"]
            assert (
                hashlib.sha256(path.read_bytes()).hexdigest() == spec["expected_sha256"]
            )
            circuit = km.Circuit.from_file(path, format="kmb")
        expected = [
            sum((v >> j & 1) << i for i, v in enumerate(values)) for j in range(35)
        ]
        hmr = c.prior.certify(str(circuit).splitlines(), expected)
        proofs.append(
            {"loader": k, "hmr": hmr, "addresses": c.p.m.N, "symbolic_word_bits": 35}
        )
        return circuit

    c.base.verify_family(build, here / "out/dfthcsos", here / "checks.json")
    (here / "proofs.json").write_text(json.dumps(proofs, indent=2) + "\n")


if __name__ == "__main__":
    main()
