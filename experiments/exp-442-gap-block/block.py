"""Compile a complete fixed-growth BM block on raw input words."""
from pathlib import Path
import random
import sys

import numpy as np

OUT = Path(__file__).resolve().parent
sys.path.insert(0, str(OUT.parent / "exp-441-gap-ratio"))
from gap import field, bm, km, p, product, words_to_bits
from sparse import ar, invert, erase, discrepancy
import seventh


def reciprocal(b, a, tmp):
    """Replace the coefficients above constant 1 by those of 1/A."""
    k = 1
    square = ar.square_columns(12)
    root = ar.inverse_columns(square)
    while (stride := 1 << k) < len(a):
        # Multiply A by its stride-th power in descending target order.
        for t in range(len(a)-1, stride-1, -1):
            for i in range(1, t//stride+1):
                j = t-stride*i
                x = a[i]
                if i == j:
                    b.cx(x, tmp)
                    x = tmp
                for _ in range(k):
                    ar.linear_inplace(b, x, square)
                if j:
                    product(b, x, a[j], a[t])
                else:
                    b.cx(x, a[t])
                for _ in range(k):
                    ar.linear_inplace(b, x, root)
                if i == j:
                    b.cx(a[i], tmp)
        k *= 2


def build(m):
    if not 2 <= m <= 35:
        raise ValueError(m)
    b = km.CircuitBuilder()
    w = [b.alloc_qubits(12) for _ in range(73)]
    a, r, pivot = w[0], w[1], w[m]
    pool = p.exp411.ScratchPool(b, list(w[70])+list(w[71]))
    g = w[72]
    # r=S1/S0. All words S2 through S(m-1) form a geometric progression.
    inv = invert(pool, a)
    tmp = pool.alloc_qubits(12)
    product(b, r, inv, tmp)
    b.swap(r, tmp)
    product(b, r, a, tmp)
    square = ar.square_columns(12)
    root = ar.inverse_columns(square)
    if m == 2:
        product(b, r, a, tmp)  # recover S1 for the degree-three term
    ar.linear_inplace(b, r, square)
    for t in range(2*m-1, m, -1):
        product(b, r, tmp if t == 3 else w[t-2], w[t])
    ar.linear_inplace(b, r, root)
    if m == 2:
        product(b, r, a, tmp)
    if m == 2:
        ar.linear_inplace(b, r, square)
        product(b, r, a, pivot)
        ar.linear_inplace(b, r, root)
    else:
        for t in range(m, 2, -1):
            product(b, r, w[t-1], w[t])
        ar.linear_inplace(b, r, square)
        product(b, r, a, w[2])
        ar.linear_inplace(b, r, root)
    product(b, pivot, inv, g)
    pool.free(tmp)
    erase(pool, a, inv)
    # Erase S0 using g=pivot/S0, keeping the leading correction in word 0.
    inv = invert(pool, g)
    product(b, pivot, inv, a)
    erase(pool, g, inv)
    b.swap(g, a)

    inv = invert(pool, pivot)
    tmp = pool.alloc_qubits(12)
    for x in w[m+1:2*m]:
        product(b, x, inv, tmp)
        b.swap(x, tmp)
        product(b, x, pivot, tmp)
    pool.free(tmp)
    erase(pool, pivot, inv)
    pool.assert_released()
    reciprocal(b, [None] + w[m+1:2*m], g)
    # C=(1+r*x)F + g*x^m. Keep the pivot and backup coefficient.
    product(b, r, w[2*m-1], a)
    for i in range(2*m-1, m+1, -1):
        product(b, r, w[i-1], w[i])
    b.cx(r, w[m+1])
    return b.finish_circuit()


def reference(rows, m):
    raw = np.zeros((len(rows), 73), dtype=np.uint16)
    raw[:, :70] = rows
    expected = raw.copy()
    expected[:, :2*m] = 0
    counts = {}
    for i, row in enumerate(rows):
        st = bm.bm_prefix_states(row[:2*m], field)[-1]
        if (st.linear_complexity, st.shift) != (m, m):
            raise ValueError((i, st))
        c = list(st.c_coefficients)+[0]*(m-len(st.c_coefficients))
        expected[i, 0] = c[-1]
        expected[i, 1] = next(iter(st.backup_coefficients), 0)
        expected[i, m] = st.last_discrepancy
        expected[i, m+1:2*m] = c[:-1]
        key = str(len(st.c_coefficients))
        counts[key] = counts.get(key, 0)+1
    return words_to_bits(raw), words_to_bits(expected), counts


def samples(m, count):
    rng = random.Random(44200+m)
    for i in range(count):
        a = rng.randrange(1, 4096)
        r = 0 if i % 8 == 0 else rng.randrange(4096)
        row = [a]
        for _ in range(m):
            row.append(field.mul(row[-1], r))
        row[m] ^= rng.randrange(1, 4096)
        row.extend(rng.randrange(4096) for _ in range(69-m))
        yield row


def cancelled(m, count):
    # Choose the final raw symbol so that C_m vanishes after the last update.
    for row in samples(m, count*2):
        if not row[1]:
            continue
        state = bm.bm_prefix_states(row[:2*m-1], field)[-1]
        c = list(state.c_coefficients)+[0]*(m-len(state.c_coefficients))
        r = state.backup_coefficients[0]
        needed = field.mul(state.last_discrepancy, field.mul(c[-1], field.inv(r)))
        row[2*m-1] ^= discrepancy(row, 2*m-1, c, field) ^ needed
        yield row
        count -= 1
        if not count:
            return


if __name__ == "__main__":
    witness = [int(i in (0, 35)) for i in range(70)]
    panels = [("roots35", [witness]), ("random_tails", list(samples(35, 1024))),
              ("cancelled", list(cancelled(35, 96)))]
    seventh.check(build(35), panels, 876, lambda rows: reference(rows, 35), "block", out=OUT)
