"""Compile the four-symbol BM decoder with fewer controlled operations."""
import json
import sys
from pathlib import Path

import numpy as np

from linear_runs import optimize

OUT = Path(__file__).resolve().parent
BASE = OUT.parent / "exp-431-p2-prefix"
sys.path.insert(0, str(BASE))
import prefix as prev
from prefix import p, km, sim, audit


class Lift(p.DirtySerialHMRControlledBuilder):
    def swap(self, left, right):
        for x, y in zip(p.exp411.items(left), p.exp411.items(right), strict=True):
            self.base.cswap(self.selector, x, y)

    def ccx(self, control1, control2, target):
        for x, y, z in zip(*(p.exp411.items(v) for v in (control1, control2, target)), strict=True):
            if all(isinstance(w, km.q) for w in (x, y, z)):
                self.base.init_and(x, y, self.hmr_wire)
                self.base.ccx(self.selector, self.hmr_wire, z)
                self.base.del_and(x, y, self.hmr_wire)
            else:
                super().ccx(x, y, z)


def term(b, x, y, target, output, selector, clean):
    # Conjugate one target bit by fanout. Existing target data cancels.
    k, *rest = p.ar.bits(output)
    for i in rest:
        b.cx(target[k], target[i])
    b.init_and(x, y, clean)
    b.ccx(selector, clean, target[k])
    b.del_and(x, y, clean)
    for i in rest:
        b.cx(target[k], target[i])


def multiply(b, left, right, target, selector, clean):
    for mask, output in p.ar.tensor(12):
        j, *rest = p.ar.bits(mask)
        for i in rest:
            b.cx(left[i], left[j])
            b.cx(right[i], right[j])
        term(b, left[j], right[j], target, output, selector, clean)
        for i in rest:
            b.cx(left[i], left[j])
            b.cx(right[i], right[j])


def product(pool, cb, left, right, target):
    multiply(cb.base, left, right, target, cb.selector, cb.hmr_wire)


def cube(cb, source, target, square, work):
    # Parities need only be clean on p2. The off-branch target is gated.
    x, y = work[:2]
    b = cb.base
    for mask, output in p.ar.tensor(12):
        for step in range(2):
            for i in p.ar.bits(mask):
                b.cx(source[i], x)
            for i, col in enumerate(square):
                if (col & mask).bit_count() & 1:
                    b.cx(source[i], y)
            if step == 0:
                term(b, x, y, target, output, cb.selector, cb.hmr_wire)


def scale(b, words, pool, selector, clean):
    # On p3/p4 both a and inv(0) are zero. Only the swap needs a guard.
    pool.available.append(clean)
    a = words[0]
    inv = p.ar.inverse(pool, a)
    tmp = pool.alloc_qubits(12)
    for ratio in words[1:]:
        p.ar.mul_xor(pool, a, ratio, tmp)
        b.cswap(selector, tmp, ratio)
        p.ar.mul_xor(pool, inv, ratio, tmp)
    pool.free(tmp)
    p.division.erase_inverse_releasing(pool, a, inv)


def main():
    data = p.prepare_corpus()
    stage, _, _, _ = p.build_stage(data, multiply=product, cube=cube,
                                   lift=Lift, cancel_cubes=True)
    tail, peak = prev.build_tail(multiply=multiply, lift=Lift, scale=scale)
    path = OUT / "compact.kmb"
    raw = prev.protect() + stage + prev.protect() + tail
    text, blocks, saved = optimize(str(raw))
    km.Circuit(text).to_file(path, format="kmb")
    c = km.Circuit.from_file(path, format="kmb")
    baseline = json.loads((BASE / "result.json").read_text())
    result = dict(sha256=audit.sha256(path), qubits=c.num_qubits, scale_peak=peak,
                  static=int(c.operation_statistics().num_toffoli_like),
                  blocks=blocks, saved=saved, pre_pass=int(raw.operation_statistics().num_toffoli_like),
                  stage=int(stage.operation_statistics().num_toffoli_like),
                  tail=int(tail.operation_statistics().num_toffoli_like), panels=[])
    if result["static"] + saved != result["pre_pass"]:
        raise ValueError("cost accounting mismatch")
    if c.num_qubits != 78 or result["static"] >= baseline["static"]:
        raise ValueError(result)
    expected = np.asarray(data["prefixes"], dtype=np.uint16)
    for panel in baseline["panels"]:
        seed = panel["seed"]
        w, aux, phase, paid = sim.simulate(km, p.exp407, c, data["input_words"], data["input_added"], seed)
        bad = np.flatnonzero((w != expected).any(1) | aux.any(1))
        if len(bad) or phase.any():
            raise ValueError((bad[:10], np.flatnonzero(phase)[:10]))
        result["panels"].append(dict(seed=seed, rows=len(w), value_errors=0, phase_errors=0,
                                     mean_toffolis=paid/len(w), baseline=panel["mean_toffolis"]))
    seen = list(expected)
    for seed, n in [(4312027, 1536), (4312028, 4096), (4322029, 8192)]:
        result[str(seed)], rows = prev.holdout(c, seen, seed, n)
        seen.extend(rows)
    print(result["static"], result["stage"], result["tail"], result["panels"])
    (OUT / "result.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
