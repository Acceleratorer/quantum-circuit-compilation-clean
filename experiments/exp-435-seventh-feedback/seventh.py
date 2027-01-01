"""Compute d6 in the seventh word without storing a second prefix."""
import sys
from pathlib import Path

OUT = Path(__file__).resolve().parent
sys.path.insert(0, str(OUT.parent / "exp-434-fifth-update"))
from update import km, p, product, multiply, update, audit
import sixth
import verify
import json
import numpy as np

ar = p.ar
SQUARE = ar.square_columns(12)
ROOT = ar.inverse_columns(SQUARE)


def extra(b, words, tmp, case23):
    sixth.extra(b, words, tmp, case23)
    dst = b.alloc_qubits(12)
    work = b.alloc_qubits(12)
    a, _, t2, u = words
    scratch = km.q(102)
    # t and u have been swapped on (3,2), and t is currently squared.
    ar.linear_inplace(b, u, SQUARE)
    product(b, a, u, work)
    b.cx(work, dst)
    for x, y in zip(work, dst):
        b.ccx(case23, x, y)
    ar.linear_inplace(b, t2, ROOT)
    multiply(b, work, t2, dst, case23, scratch)
    ar.linear_inplace(b, t2, SQUARE)
    product(b, a, u, work)
    ar.linear_inplace(b, u, ROOT)
    b.cx(km.q(73), case23)
    ar.linear_inplace(b, t2, SQUARE)
    multiply(b, a, t2, dst, case23, scratch)
    ar.linear_inplace(b, t2, ROOT)
    b.cx(km.q(73), case23)


def fifth(b, q, *, multiply=multiply):
    sixth.correction(b, q, multiply=multiply)
    c, e, f, dst = q[:12], q[12:24], q[48:60], q[72:84]
    last, work = q[852:864], q[870:882]
    low, mid, high = q[867:870]
    flag, clean = q[896:898]

    def toggle(pattern):
        p.exp415.mcx_pattern(b, pattern, flag, q[84:88])

    # The extra p2 term is last*(C1^2+C2)^2.
    p2 = [(q[864], 0), (low, 0), (mid, 1)]
    toggle(p2)
    ar.linear_inplace(b, c, SQUARE)
    b.cx(c, e)
    ar.linear_inplace(b, e, SQUARE)
    multiply(b, last, e, dst, flag, clean)
    ar.linear_inplace(b, e, ROOT)
    b.cx(c, e)
    toggle(p2)

    # The next contribution is d4 times the degree-two coefficient
    # of 1/(C4*C5). At shift one C1 equals B1.
    product(b, last, f, work)
    product(b, work, c, dst)
    ar.linear_inplace(b, c, ROOT)
    for shift in (1, 2):
        pattern = [(low, shift & 1), (mid, shift >> 1), (high, 0)]
        toggle(pattern)
        if shift == 1:
            ar.linear_inplace(b, f, SQUARE)
        multiply(b, work, f, dst, flag, clean)
        if shift == 1:
            ar.linear_inplace(b, f, ROOT)
        toggle(pattern)
    product(b, last, f, work)


def sixth_step(b, q, *, multiply=multiply):
    # The degree-one coefficient of 1/(C5*C6) is f5 at shift one.
    f, dst, last = q[60:72], q[72:84], q[852:864]
    flag, clean = q[896:898]
    pattern = [(q[867], 1), (q[868], 0), (q[869], 0)]
    p.exp415.mcx_pattern(b, pattern, flag, q[84:88])
    ar.linear_inplace(b, f, SQUARE)
    multiply(b, last, f, dst, flag, clean)
    ar.linear_inplace(b, f, ROOT)
    p.exp415.mcx_pattern(b, pattern, flag, q[84:88])


def build():
    return sixth.initial_bank(extra) + update(fifth) + update(sixth_step, sixth=True)


def check(circuit, panels, width, reference, stem, out=OUT):
    lines = str(circuit).splitlines()
    if any(line.split()[0] not in {"X", "CX", "CCX", "CSWAP", "SWAP"} for line in lines):
        raise ValueError("not a permutation")
    report = {"panels": {}}
    circuits = {}
    for name, c in (("forward", circuit), ("reverse", km.Circuit("\n".join(reversed(lines))))):
        path = out / (stem + "_" + name + ".kmb")
        c.to_file(path, format="kmb")
        c = km.Circuit.from_file(path, format="kmb")
        if c.num_qubits != width or c.num_bits:
            raise ValueError("width mismatch")
        circuits[name] = c
        report[name] = dict(sha256=audit.sha256(path), width=width,
                            static=int(c.operation_statistics().num_toffoli_like))
    print(report, flush=True)
    for label, rows in panels:
        raw, target, counts = reference(rows)
        stats = dict(rows=len(rows), transitions=counts)
        for name, src, dst in (("forward", raw, target), ("reverse", target, raw)):
            s = km.Simulator(batch_size=len(rows), seed=435, debug_print=False, counting_operations=True)
            s.use_same_registers_as(circuits[name])
            wires = km.array([km.q(i) for i in range(width)])
            s.write_across_shots(wires, src)
            s.do(circuits[name])
            diff = np.asarray(s.read_across_shots(wires)) != dst
            bad = np.flatnonzero(diff.any(0))
            phase = int(np.count_nonzero(s.read_phase_flipped_across_shots()))
            if len(bad) or phase:
                raise ValueError((label, name, len(bad), phase,
                                  [(rows[i], np.flatnonzero(diff[:, i])) for i in bad[:3]]))
            stats[name] = dict(value_errors=0, phase_errors=0,
                               mean_toffolis=s.operation_statistics().num_toffoli_like/len(rows))
        print(label, len(rows), len(counts), flush=True)
        report["panels"][label] = stats
    (out / (stem + ".json")).write_text(json.dumps(report, indent=2) + "\n", encoding="utf8")


def reference(rows):
    raw, target, counts = verify.reference(rows, False, True)
    for i, row in enumerate(rows):
        c = p.exp407.bm.bm_prefix_states(row, p.FIELD)[-1].key()[0]
        value = 0
        for x, y in zip(c, reversed(row)):
            value ^= p.FIELD.mul(x, y)
        target[72:84, i] ^= ((value >> np.arange(12)) & 1).astype(bool)
    return raw, target, counts


if __name__ == "__main__":
    check(build(), verify.panels(True), 898, reference, "feedback")
