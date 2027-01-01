"""Fuse the eighth discrepancy into the packed seven-symbol encoder."""
from pathlib import Path
import sys
import numpy as np

OUT = Path(__file__).resolve().parent
sys.path.insert(0, str(OUT.parent / "exp-435-seventh-feedback"))
import seventh
import state7
from seventh import ar, km, multiply, p, product, sixth, update, SQUARE, ROOT


def add_if(b, flag, src, dst):
    for x, y in zip(src, dst, strict=True):
        b.ccx(flag, x, y)


def toggle(b, q, pattern):
    p.exp415.mcx_pattern(b, pattern, q[896], q[96:102])


def shift(q, n):
    return [(q[867+i], (n >> i) & 1) for i in range(3)]


def extra(b, words, tmp, case23):
    seventh.extra(b, words, tmp, case23)
    dst = b.alloc_qubits(12)
    work = km.array([km.q(i) for i in range(115, 127)])
    scratch = km.q(102)
    a, r, t2, u = words
    # tmp = a*t^2. On the (3,2) path t and u are exchanged.
    ar.linear_inplace(b, u, SQUARE)
    product(b, a, u, work)
    ar.linear_inplace(b, u, ROOT)
    for step in range(2):
        add_if(b, case23, u, r)
        add_if(b, case23, t2, r)
        if step == 0:
            product(b, work, r, dst)
    ar.linear_inplace(b, u, SQUARE)
    product(b, a, u, work)
    ar.linear_inplace(b, u, ROOT)
    ar.linear_inplace(b, t2, SQUARE)
    multiply(b, tmp, t2, dst, case23, scratch)
    ar.linear_inplace(b, t2, ROOT)

    b.cx(km.q(73), case23)  # select (3,2)
    product(b, tmp, t2, work)
    ar.linear_inplace(b, t2, ROOT)
    multiply(b, work, t2, dst, case23, scratch)
    ar.linear_inplace(b, t2, SQUARE)
    product(b, tmp, t2, work)
    ar.linear_inplace(b, a, SQUARE)
    multiply(b, a, t2, dst, case23, scratch)
    ar.linear_inplace(b, a, ROOT)
    b.cx(km.q(73), case23)


def fifth(b, q, *, multiply=multiply):
    seventh.fifth(b, q, multiply=multiply)
    c, e, f, dst = q[:12], q[12:24], q[48:60], q[84:96]
    r, last, work = q[840:852], q[852:864], q[870:882]
    flag, scratch = q[896:898]
    # Remaining terms of the four-symbol prediction.
    ar.linear_inplace(b, last, SQUARE)
    add_if(b, q[866], last, dst)
    ar.linear_inplace(b, last, ROOT)
    p1 = [(q[864], 1), (q[867], 1)]
    toggle(b, q, p1)
    for _ in range(2):
        ar.linear_inplace(b, c, SQUARE)
    multiply(b, last, c, dst, flag, scratch)
    for _ in range(2):
        ar.linear_inplace(b, c, ROOT)
    toggle(b, q, p1)

    p2 = [(q[864], 0), (q[867], 0), (q[868], 1)]
    toggle(b, q, p2)
    for step in range(2):
        ar.linear_inplace(b, c, SQUARE)
        b.cx(c, e)
        ar.linear_inplace(b, e, SQUARE)
        product(b, last, e, work)
        ar.linear_inplace(b, e, ROOT)
        b.cx(c, e)
        ar.linear_inplace(b, c, ROOT)
        if step == 0:
            b.cx(r, c)
            multiply(b, work, c, dst, flag, scratch)
            b.cx(r, c)
    toggle(b, q, p2)

    # d4*f4 = last*f4^2, shared by shifts 1, 2 and 3.
    ar.linear_inplace(b, f, SQUARE)
    product(b, last, f, work)
    toggle(b, q, shift(q, 1))
    ar.linear_inplace(b, c, SQUARE)
    for x in (f, c):
        b.cx(x, e)
    multiply(b, work, e, dst, flag, scratch)
    for x in (c, f):
        b.cx(x, e)
    ar.linear_inplace(b, c, ROOT)
    toggle(b, q, shift(q, 1))
    toggle(b, q, shift(q, 2))
    b.cx(r, c)
    multiply(b, work, c, dst, flag, scratch)
    b.cx(r, c)
    toggle(b, q, shift(q, 2))
    toggle(b, q, shift(q, 3))
    add_if(b, flag, work, dst)
    toggle(b, q, shift(q, 3))
    product(b, last, f, work)
    ar.linear_inplace(b, f, ROOT)


def sixth_step(b, q, *, multiply=multiply):
    seventh.sixth_step(b, q, multiply=multiply)
    c, f, dst = q[:12], q[60:72], q[84:96]
    last, work = q[852:864], q[882:894]
    flag, scratch = q[896:898]
    product(b, last, f, work)
    ar.linear_inplace(b, c, SQUARE)
    product(b, work, c, dst)
    ar.linear_inplace(b, c, ROOT)
    for n in (1, 2):
        toggle(b, q, shift(q, n))
        if n == 1:
            ar.linear_inplace(b, f, SQUARE)
        multiply(b, work, f, dst, flag, scratch)
        if n == 1:
            ar.linear_inplace(b, f, ROOT)
        toggle(b, q, shift(q, n))
    product(b, last, f, work)


def seventh_step(b, q, *, multiply=multiply):
    f, dst, last = q[72:84], q[84:96], q[852:864]
    toggle(b, q, shift(q, 1))
    ar.linear_inplace(b, f, SQUARE)
    multiply(b, last, f, dst, q[896], q[897])
    ar.linear_inplace(b, f, ROOT)
    toggle(b, q, shift(q, 1))


def build():
    return (sixth.initial_bank(extra) + update(fifth) + update(sixth_step, sixth=True)
            + state7.update7(seventh_step))


def reference(rows):
    raw, expected, counts = state7.reference(rows)
    for i, row in enumerate(rows):
        c = p.exp407.bm.bm_prefix_states(row, p.FIELD)[-1].key()[0]
        value = 0
        for x, y in zip(c, reversed(row)):
            value ^= p.FIELD.mul(x, y)
        expected[84:96, i] ^= ((value >> np.arange(12)) & 1).astype(bool)
    return raw, expected, counts


if __name__ == "__main__":
    seventh.check(build(), state7.panels(), 900, reference, "feedback", out=OUT)
