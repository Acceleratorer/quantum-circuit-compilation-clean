"""Measurement-free four-symbol BM encoder and decoder."""
import json
import sys
from pathlib import Path

import numpy as np

OUT = Path(__file__).resolve().parent
sys.path.insert(0, str(OUT.parent / "exp-432-compact-prefix"))
import compact as old
from compact import p, km, prev, audit, sim, optimize

ar = p.ar


class Exact:
    """Use a coherent AND and its inverse on a known clean wire."""

    def __init__(self, base):
        self.base = base

    def __getattr__(self, name):
        return getattr(self.base, name)

    def init_and(self, x, y, z):
        self.base.ccx(x, y, z)

    del_and = init_and


class Lift(old.Lift):
    def __init__(self, base, *args):
        super().__init__(Exact(base), *args)


def multiply(b, *args):
    old.multiply(Exact(b), *args)


def routed_scale(b, word, factor, inverse, tmp, grow):
    """Multiply on growth, restoring a clean word on both paths."""
    product(b, word, factor, tmp)
    b.cswap(grow, word, tmp)
    # Growth must cancel the old word, while non-growth cancels word*factor.
    b.cswap(grow, factor, inverse)
    product(b, word, factor, tmp)
    b.cswap(grow, factor, inverse)


def masked_product(b, x, y, dst, control, clean_word):
    """Gate a whole operand once. The workspace must start at zero."""
    for stage in range(2):
        for a, z in zip(x, clean_word, strict=True):
            b.ccx(control, a, z)
        if stage == 0:
            product(b, clean_word, y, dst)


class Tape:
    def __init__(self):
        self.ops = []

    def cx(self, a, b):
        self.ops.append(("cx", a, b))

    def swap(self, a, b):
        self.ops.append(("swap", a, b))

    def ccx(self, a, b, c):
        self.ops.append(("ccx", a, b, c))


def product(b, x, y, z):
    """XOR x*y into z without scratch. The three registers are disjoint."""
    for mask, out in ar.tensor(len(x)):
        i, *rest = ar.bits(mask)
        j, *fan = ar.bits(out)
        for k in rest:
            b.cx(x[k], x[i])
            b.cx(y[k], y[i])
        for k in fan:
            b.cx(z[j], z[k])
        b.ccx(x[i], y[i], z[j])
        for k in fan:
            b.cx(z[j], z[k])
        for k in rest:
            b.cx(x[k], x[i])
            b.cx(y[k], y[i])


def norm(b, x, z, kval):
    k = len(z)
    square = ar.square_columns(k)
    ar.linear_xor(b, x[:k], z, square)
    ar.linear_xor(b, x[k:], z, [ar.field(k).mul(kval, v) for v in square])
    product(b, x[:k], x[k:], z)


def tower(tape, x, y, spare):
    """Compute the inverse in a zero target. Use half of y for the norm."""
    if len(x) == 3:
        for mask, value in enumerate(ar.inverse3_anf()):
            bits = list(ar.bits(mask))
            for out in ar.bits(value):
                if len(bits) == 1:
                    tape.cx(x[bits[0]], y[out])
                elif len(bits) == 2:
                    tape.ccx(x[bits[0]], x[bits[1]], y[out])
                else:
                    raise ValueError("unexpected inverse degree")
        return
    k = len(x) // 2
    to, frm, kval = ar.tower(len(x))
    ar.linear_inplace(tape, x, to)
    sub = spare[:k]
    norm(tape, x, y[:k], kval)
    tower(tape, y[:k], sub, spare[k:])
    norm(tape, x, y[:k], kval)
    for a, c in zip(x[:k], x[k:]):
        tape.cx(c, a)
    product(tape, x[:k], sub, y[:k])
    product(tape, x[k:], sub, y[k:])
    for a, c in zip(x[:k], x[k:]):
        tape.cx(c, a)
    # N(x^-1) = N(x)^-1, including the zero-preserving convention.
    norm(tape, y, sub, kval)
    ar.linear_inplace(tape, x, frm)
    ar.linear_inplace(tape, y, frm)


def invert(b, x, target=None, *, undo=False):
    if target is None:
        target = b.alloc_qubits(12)
    spare = b.alloc_qubits(9)
    tape = Tape()
    tower(tape, x, target, spare)
    for name, *args in (reversed(tape.ops) if undo else tape.ops):
        getattr(b, name)(*args)
    b.free(spare)
    return target


def erase(b, x, target):
    invert(b, x, target, undo=True)
    b.free(target)


def scale(b, words, pool, selector, clean):
    a = words[0]
    inv = invert(pool, a)
    tmp = pool.alloc_qubits(12)
    for ratio in words[1:]:
        product(b, a, ratio, tmp)
        b.cswap(selector, tmp, ratio)
        product(b, inv, ratio, tmp)
    pool.free(tmp)
    erase(pool, a, inv)


def build(data, *, scaling=scale, before_stage=None):
    stage, _, _, _ = p.build_stage(data, multiply=old.product, cube=old.cube,
                                   lift=Lift, cancel_cubes=True, invert=invert, erase=erase)
    tail, _ = prev.build_tail(multiply=multiply, lift=Lift, scale=scaling, invert=invert, erase=erase)
    if before_stage is not None:
        stage = before_stage + stage
    raw = prev.protect() + stage + prev.protect() + tail
    text, _, _ = optimize(str(raw))
    lines = text.splitlines()
    allowed = {"X", "CX", "CCX", "SWAP", "CSWAP"}
    if any(line.split()[0] not in allowed for line in lines):
        raise ValueError("not a permutation circuit")
    return km.Circuit("\n".join(reversed(lines))), km.Circuit(text)


def main():
    data = p.prepare_corpus()
    circuits = {}
    report = {}
    for name, circuit in zip(("encoder", "decoder"), build(data)):
        path = OUT / (name + ".kmb")
        circuit.to_file(path, format="kmb")
        c = km.Circuit.from_file(path, format="kmb")
        if c.num_qubits != 78 or c.num_bits:
            raise ValueError("unexpected width or classical bits")
        circuits[name] = c
        report[name] = dict(sha256=audit.sha256(path), qubits=c.num_qubits,
                            static=int(c.operation_statistics().num_toffoli_like))
    print(report, flush=True)
    panels = []
    seen = list(data["prefixes"])
    for seed, n in [(433, 768), (4312027, 1536), (4312028, 4096), (4322029, 8192), (4332030, 16384)]:
        if seed == 433:
            rows = list(seen)
        else:
            _, rows = prev.holdout(circuits["decoder"], seen, seed, n)
            seen.extend(rows)
        states = [p.exp407.bm.bm_prefix_states(row, p.FIELD)[-1].key() for row in rows]
        w, a = map(np.asarray, zip(*(p.exp407.state_register(s) for s in states)))
        raw = np.asarray(rows, dtype=np.uint16)
        clean = np.zeros_like(a)
        for name, inputs, targets in (("encoder", (raw, clean), (w, a)), ("decoder", (w, a), (raw, clean))):
            words, added, phase, paid = sim.simulate(km, p.exp407, circuits[name], *inputs, seed)
            bad = (words != targets[0]).any(1) | (added != targets[1]).any(1)
            if bad.any() or phase.any():
                raise ValueError((name, seed, np.flatnonzero(bad)[:10], int(phase.sum())))
            panels.append(dict(name=name, seed=seed, rows=len(rows), value_errors=0,
                               phase_errors=0, mean_toffolis=paid/len(rows)))
    report["panels"] = panels
    (OUT / "result.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf8")


if __name__ == "__main__":
    main()
