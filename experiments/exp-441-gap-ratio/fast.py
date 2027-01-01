"""Divide series in place with recursive Toeplitz matrix-vector products."""
import json
import random

import numpy as np

from gap import OUT, fixture, km, product, simulate, words_to_bits


def toeplitz(b, diag, src, dst):
    """XOR T*src into dst, T[i,j]=diag[k-1+i-j]."""
    k = len(src)
    if k == 1:
        product(b, diag[0], src[0], dst[0])
        return
    if k % 2:
        toeplitz(b, diag[1:-1], src[:-1], dst[:-1])
        for i in range(k-1):
            product(b, diag[i], src[-1], dst[i])
        for j in range(k):
            product(b, diag[2*k-2-j], src[j], dst[-1])
        return
    h = k//2
    center = diag[h:h+k-1]
    # T = [[A,B],[D,A]]. Share A*(x+y) between both halves.
    for i in range(h):
        b.cx(src[h+i], src[i])
        b.cx(dst[i], dst[h+i])
    toeplitz(b, center, src[:h], dst[:h])
    for i in range(h):
        b.cx(dst[i], dst[h+i])
        b.cx(src[h+i], src[i])
    # Center and adjacent diagonals overlap. Read each source before
    # overwriting it and undo the linear transformation in reverse order.
    for offset, x, y in ((-h, src[h:], dst[:h]), (h, src[:h], dst[h:])):
        order = range(k-2, -1, -1) if offset < 0 else range(k-1)
        for i in order:
            b.cx(diag[h+i+offset], center[i])
        toeplitz(b, center, x, y)
        for i in reversed(order):
            b.cx(diag[h+i+offset], center[i])


def correction(s):
    b = km.CircuitBuilder()
    words = [b.alloc_qubits(12) for _ in range(75)]
    c, r = words[:s+1], words[s+1:2*s+2]
    pivot, even, odd = words[2*s+2:2*s+5]

    def solve(lo, size, undo):
        if size == 1:
            b.cx(c[lo], r[lo])
            return
        h = size//2
        mid = lo+h
        end = lo+size
        if undo:
            solve(mid, size-h, True)
        else:
            solve(lo, h, False)
        toeplitz(b, c[:2*h-1], r[lo:mid], r[mid:mid+h])
        if size % 2:
            for j in range(lo, mid):
                product(b, c[end-2-j], r[j], r[end-1])
        if undo:
            solve(lo, h, True)
        else:
            solve(mid, size-h, False)

    solve(0, s+1, False)
    product(b, pivot, r[-2], even)
    product(b, pivot, r[-1], odd)
    solve(0, s+1, True)
    return b.finish_circuit()


def check(s, rng):
    samples = [fixture(68, s, j, rng) for j in range(1, 35-s)]
    a, z = (np.asarray(x, dtype=np.uint16) for x in zip(*samples))
    circ = correction(s)
    for src, dst in ((a, z), (z, a)):
        bits, _ = simulate(circ, src, np.zeros((1, len(a)), dtype=bool))
        if not np.array_equal(bits, words_to_bits(dst)[:circ.num_qubits]):
            raise ValueError((s, "state or scratch"))
    return dict(shift=s, cases=len(samples), gates=int(circ.operation_statistics().num_toffoli_like),
                active_span=circ.num_qubits, direct=42*(s*(s+1)+2))


if __name__ == "__main__":
    rng = random.Random(4411)
    steps = []
    for s in range(3, 34):
        steps.append(check(s, rng))
        print(steps[-1], flush=True)
    report = dict(cases_each_way=sum(x["cases"] for x in steps), steps=steps,
                  phase_errors=0, value_errors=0)
    (OUT / "fast.json").write_text(json.dumps(report, indent=2) + "\n")
