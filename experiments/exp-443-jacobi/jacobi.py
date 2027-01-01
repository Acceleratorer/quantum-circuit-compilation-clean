"""Fixed-width Jacobi fraction encoder on 70 raw field words."""
import json
import re
from functools import cache
from pathlib import Path
import sys

import numpy as np

OUT = Path(__file__).resolve().parent
sys.path.insert(0, str(OUT.parent / "exp-442-gap-block"))
from block import ar, bm, erase, field, invert, km, p, product, words_to_bits
from shared import fixtures


def panel():
    kept, skipped = [], []
    for label, _, row in fixtures():
        states = bm.bm_prefix_states(row, field)
        changes = [i for i in range(70) if states[i+1].linear_complexity > states[i].linear_complexity]
        if changes == list(range(0, 2*len(changes), 2)):
            kept.append(list(row))
        else:
            skipped.append(list(row))
    return kept, skipped


def targets(rows):
    expected = np.zeros((len(rows), 72), dtype=np.uint16)
    for i, row in enumerate(rows):
        c = bm.bm_prefix_states(row, field)[-1].c_coefficients
        if not row[0]:
            if any(row):
                raise ValueError("delayed start")
            continue
        expected[i, 0] = row[0]
        expected[i, 1:1+len(c)] = c
        inv = field.inv(row[0])
        for t in range(1, 35):
            v = row[t]
            for a, x in zip(c, reversed(row[:t])):
                v ^= field.mul(a, x)
            expected[i, 35+t] = field.mul(v, inv)
    return expected


def classical(row):
    words = list(row)
    for off in range(0, 70, 2):
        a = words[off]
        if not a:
            if any(words[off+1:]):
                raise ValueError("internal zero pivot")
            break
        inv = field.inv(a)
        h = [field.mul(v, inv) for v in words[off:]]
        for t in range(1, len(h)):
            acc = h[t]
            for j in range(1, t):
                acc ^= field.mul(h[j], words[off+t-j])
            words[off+t] = acc
    c, d = [1, words[69]], [1]
    for off in range(67, 0, -2):
        a, beta = words[off:off+2]
        y = c + [0]
        for j, v in enumerate(c):
            y[j+1] ^= field.mul(a, v)
        for j, v in enumerate(d):
            y[j+2] ^= field.mul(beta, v)
        c, d = y, c
    return [words[0], *c[1:], *d[1:], 0, 0]


def registers():
    b = km.CircuitBuilder()
    w = [b.alloc_qubits(12) for _ in range(72)]
    pool = p.exp411.ScratchPool(b, list(w[70])+list(w[71]))
    return b, w, pool


def scale(b, pool, x, words, divide):
    inv = invert(pool, x)
    tmp = pool.alloc_qubits(12)
    for v in words:
        product(b, v, inv if divide else x, tmp)
        b.swap(v, tmp)
        product(b, v, x if divide else inv, tmp)
    pool.free(tmp)
    erase(pool, x, inv)
    pool.assert_released()


@cache
def template(k, kind):
    # Compile once for each Frobenius power and aliasing pattern.
    b = km.CircuitBuilder()
    x, y, z = [b.alloc_qubits(12) for _ in range(3)]
    if kind == "same":
        b.cx(y, x)
    sq = ar.square_columns(12)
    for _ in range(k):
        ar.linear_inplace(b, x, sq)
    if kind == "linear":
        b.cx(x, z)
    else:
        product(b, x, y, z)
    for _ in range(k):
        ar.linear_inplace(b, x, ar.inverse_columns(sq))
    if kind == "same":
        b.cx(y, x)
    return re.sub(r"q(\d+)", lambda m: "q{"+m[1]+"}", str(b.finish_circuit()).strip())


def extract(off):
    b, w, pool = registers()
    scale(b, pool, w[off], w[off+1:70], True)
    yield b.finish_circuit()
    slots = [tuple(range(i*12, i*12+12)) for i in range(72)]
    k = 1
    while (stride := 1 << k) < 70-off:
        chunks = []
        for t in range(69-off, stride-1, -1):
            for i in range(1, t//stride+1):
                j = t-stride*i
                kind = "same" if i == j else "linear" if not j else "normal"
                ids = slots[70 if i == j else off+i] + slots[off+j] + slots[off+t]
                chunks.append(template(k, kind).format(*ids))
        yield km.Circuit("\n".join(chunks))
        k *= 2


def fold():
    c, d = [69], []
    for off in range(67, 0, -2):
        b, w, pool = registers()
        alpha, beta = w[off], w[off+1]
        if d:
            scale(b, pool, beta, [w[i] for i in d], False)
        out = [off, off+1] + d
        for j, idx in enumerate(c):
            product(b, alpha, w[idx], w[out[j+1]])
        # Keep alpha live until the last product.
        for j, idx in enumerate(c):
            b.cx(w[idx], w[out[j]])
        c, d = out, c
        yield b.finish_circuit()
    b, w, _ = registers()
    order = list(range(70))
    for dest, source in enumerate(c+d, 1):
        idx = order.index(source)
        if dest != idx:
            b.swap(w[dest], w[idx])
            order[dest], order[idx] = order[idx], order[dest]
    yield b.finish_circuit()


def test_classical():
    rows, skipped = panel()
    expected = targets(rows)
    for i, row in enumerate(rows):
        if not np.array_equal(classical(row), expected[i]):
            raise ValueError(("classical", i))
    for row in skipped:
        try:
            classical(row)
        except ValueError:
            continue
        raise ValueError("unexpected valid schedule")
    print(len(rows), len(skipped), flush=True)


if __name__ == "__main__":
    test_classical()
