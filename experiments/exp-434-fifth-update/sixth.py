"""Accumulate the next discrepancy while the pivot words are live."""
from functools import partial
import re

from update import km, p, product, multiply
import encoder
import feedback

ar = p.ar


def extra(b, words, tmp, case23):
    # The (3,2) ratios have already been swapped. t is squared here.
    a, r, t2, u = words
    residual = km.q(73)
    nxt = b.alloc_qubits(12)
    scratch = b.alloc_qubits(1)[0]
    square = ar.square_columns(12)
    root = ar.inverse_columns(square)

    def adjust():
        for x, y, z in zip(u, t2, r):
            b.ccx(case23, x, z)
            b.ccx(case23, y, z)
        b.cx(residual, case23)  # now selects (3,2)
        for i, col in enumerate(root):
            for j in ar.bits(col):
                b.ccx(case23, t2[i], r[j])
        b.cx(residual, case23)

    adjust()
    product(b, tmp, r, nxt)
    adjust()
    ar.linear_inplace(b, u, square)
    multiply(b, a, u, nxt, residual, scratch)
    ar.linear_inplace(b, u, root)
    b.cx(residual, case23)
    for i, col in enumerate(square):
        for j in ar.bits(col):
            b.ccx(case23, a[i], nxt[j])
    b.cx(residual, case23)


def initial_bank(extra_fn=extra):
    enc, _ = encoder.build(p.prepare_corpus(),
                           scaling=partial(feedback.scale_feedback, extra=extra_fn),
                           before_stage=feedback.p2_feedback())

    def place(match):
        i = int(match[1])
        if i < 48:
            return f"q{i}"
        if i < 78:
            return f"q{i+792}"
        if i < 102:
            return f"q{i-30}"
        if i == 102:
            return "q870"
        if i < 115:
            return f"q{i-31}"
        if i < 127:
            return f"q{i+756}"
        if i < 139:
            return f"q{i-43}"
        raise ValueError(i)

    return km.Circuit(re.sub(r"\bq(\d+)\b", place, str(enc)))


def correction(b, q, *, multiply=multiply):
    # f already equals d4 / last. C and B still contain the four-word state.
    c, f, nxt = q[:12], q[48:60], q[60:72]
    r, last, tmp = q[840:852], q[852:864], q[870:882]
    low, mid, high = q[867:870]
    flag, scratch = q[896:898]
    square = ar.square_columns(12)
    root = ar.inverse_columns(square)

    def select(pattern):
        p.exp415.mcx_pattern(b, pattern, flag, q[72:76])

    one = [(low, 1), (mid, 0), (high, 0)]
    select(one)
    ar.linear_inplace(b, f, square)
    multiply(b, last, f, nxt, flag, scratch)
    ar.linear_inplace(b, f, root)
    select(one)

    ar.linear_inplace(b, c, square)
    product(b, last, c, tmp)
    ar.linear_inplace(b, c, root)
    p1 = [(q[864], 1), (low, 1)]
    select(p1)
    for x, y in zip(tmp, nxt):
        b.ccx(flag, x, y)
    select(p1)
    p2 = [(q[864], 0), (low, 0), (mid, 1)]
    select(p2)
    b.cx(r, c)
    multiply(b, tmp, c, nxt, flag, scratch)
    b.cx(r, c)
    select(p2)
    ar.linear_inplace(b, c, square)
    product(b, last, c, tmp)
    ar.linear_inplace(b, c, root)
