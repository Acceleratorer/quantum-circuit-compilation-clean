"""Advance the seven-symbol bank with the eighth discrepancy."""
from eighth import OUT, build, km, p, product, multiply, seventh, state7
from encoder import masked_product, routed_scale, invert, erase
import itertools
import numpy as np


def update8(*, routed=False):
    b = km.CircuitBuilder()
    q = b.alloc_qubits(900)
    c1, c2, c3, c4, c5, c6, c7, f = (q[i:i+12] for i in range(0, 96, 12))
    r, last, b2, b3 = q[840:852], q[852:864], q[870:882], q[882:894]
    l0, l1, l2, s0, s1, s2 = q[864:870]
    grow, h3, flag, spare, h4, h5 = q[894:900]
    pool = p.exp411.ScratchPool(b, list(c6) + list(c7))

    def match(pattern, dst):
        p.exp415.mcx_pattern(b, pattern, dst, q[96:102])

    def shift(k):
        return [(wire, (k >> j) & 1) for j, wire in enumerate((s0, s1, s2))]

    def copy(control, x, y):
        for a, z in zip(x, y, strict=True):
            b.ccx(control, a, z)

    def zero(x):
        p.exp406.pivot.zero_xor(b, x, flag, c7[:11])

    def length(n):
        return [(wire, (n >> j) & 1) for j, wire in enumerate((l0, l1, l2))]

    # Only L=0 has shift eight. Free its high bit for history.
    match(length(0), h5)
    match(length(6), flag)
    b.cswap(flag, c6, b3)
    match(length(6), flag)
    match(length(7), flag)
    copy(flag, last, c7)
    match(length(7), flag)
    inv = invert(pool, last)
    tmp = pool.alloc_qubits(12)
    product(b, f, inv, tmp)
    b.swap(f, tmp)
    product(b, f, last, tmp)
    pool.free(tmp)
    erase(pool, last, inv)
    zero(f)
    match([(l2, 0), (flag, 0)], grow)
    zero(f)
    match([(grow, 1), *shift(3)], h3)
    match([(grow, 1), *shift(4)], h4)
    match([(grow, 1), (l0, 0), *shift(5)], h5)

    # Scale the old backup and pivot before updating the growth branches.
    inv = invert(pool, f)
    tmp = pool.alloc_qubits(12)
    for word in (last, r, b2):
        if routed:
            routed_scale(b, word, f, inv, tmp, grow)
            continue
        multiply(b, word, f, tmp, grow, spare)
        b.cswap(grow, word, tmp)
        multiply(b, word, inv, tmp, grow, spare)
    pool.free(tmp)
    erase(pool, f, inv)
    pool.assert_released()

    def conditional(x, y, dst):
        if routed:
            masked_product(b, x, y, dst, flag, c7)
        else:
            multiply(b, x, y, dst, flag, spare)


    # Before the growth writes, C6 is available to reconstruct the
    # previous C3 = (C2 + (C1+B1)*B1)*B1 on the high-L shift-three path.
    high3 = [(l2, 1), *shift(3)]
    match(high3, flag)
    conditional(f, r, c4)
    copy(flag, f, c3)
    copy(flag, c3, f)
    b.cx(r, c1)
    product(b, c1, r, c2)
    conditional(c2, r, f)
    product(b, c1, r, c2)
    b.cx(r, c1)
    match(high3, flag)

    copy(grow, c3, b3)
    b.cswap(grow, b2, c5)
    copy(grow, c2, b2)
    b.cswap(h3, r, c4)
    b.cswap(h4, r, c5)
    b.cswap(h5, r, c6)
    copy(grow, c1, r)

    # Only L=4 can have a real B3 here. L=6 parks C6 in that slot.
    match(length(4) + shift(1), flag)
    conditional(f, b3, c4)
    match(length(4) + shift(1), flag)

    match(shift(1), flag)
    for src, dst in ((r, c2), (b2, c3)):
        conditional(f, src, dst)
    copy(flag, f, c1)
    copy(flag, c1, f)
    copy(flag, r, f)
    match(shift(1), flag)

    # For L>=4 at shift two the old C2 is B2+(C1+B1)*B1.
    match(shift(2), flag)
    conditional(f, r, c3)
    conditional(f, b2, c4)
    copy(flag, f, c2)
    copy(flag, c2, f)
    copy(flag, b2, f)
    b.cx(r, c1)
    conditional(c1, r, f)
    b.cx(r, c1)
    match(shift(2), flag)

    copy(h3, f, c3)
    copy(h3, c3, f)
    copy(h3, b3, f)
    match(shift(4), flag)
    copy(flag, f, c4)
    copy(flag, c4, f)
    b.ccx(flag, l2, spare)
    copy(spare, last, f)
    b.ccx(flag, l2, spare)
    match(shift(4), flag)
    for k, word in ((5, c5), (6, c6)):
        match(shift(k), flag)
        b.cswap(flag, f, word)
        match(shift(k), flag)

    # Increment for non-growth, otherwise reset shift and set L to 8-L.
    match([(grow, 0), (s0, 1), (s1, 1)], s2)
    match([(grow, 0), (s0, 1)], s1)
    match([(grow, 0)], s0)
    b.cx(grow, flag)
    match([(grow, 1), (l0, 0), (l1, 0)], flag)
    b.cx(flag, s2)
    b.cx(flag, l2)
    match([(grow, 1), (l0, 0), (l1, 0)], flag)
    b.cx(grow, flag)
    b.cx(h3, s2)
    b.ccx(grow, l0, s1)
    b.ccx(grow, l1, s1)
    b.cx(h5, s1)
    b.cx(h3, s1)
    match([(grow, 1), (l0, 0)], s0)
    b.cx(h5, s0)
    b.cx(h4, s0)
    b.ccx(grow, l0, l1)

    # Resolve three possible origins of (5,1) and two of (6,1).
    zero(c4)
    match([(grow, 1), (l0, 1), (l1, 0), (h3, 0), (flag, 0)], h4)
    zero(c4)
    b.cx(b3, c3)
    zero(c3)
    match([(grow, 1), (l0, 1), (l1, 0), (flag, 0)], h3)
    zero(c3)
    b.cx(b3, c3)
    zero(c5)
    match([(grow, 1), (l0, 0), (l1, 1), (flag, 0)], h5)
    zero(c5)
    for n, op in ((6, "restore"), (7, "copy")):
        pattern = [(grow, 0), *length(n)]
        match(pattern, flag)
        if op == "restore":
            b.cswap(flag, c6, b3)
        else:
            copy(flag, last, c7)
        match(pattern, flag)
    match([(grow, 1), *length(7)], flag)
    b.cswap(flag, f, c7)
    match([(grow, 1), *length(7)], flag)
    match([(grow, 1), *length(0)], h4)
    match([(grow, 0), (l1, 0), (l2, 0)], h5)
    match([*shift(1), (h5, 0)], grow)
    return b.finish_circuit()



def panels():
    root = next(i for i in range(4096) if p.FIELD.mul(i, i) ^ i ^ 1 == 0)
    yield "embedded_gf4", list(itertools.product((0, 1, root, root ^ 1), repeat=8))
    rng = np.random.default_rng(4378)
    for label, rows in state7.panels():
        if label == "forced_discrepancies":
            extra = []
            for row in rows:
                c = p.exp407.bm.bm_prefix_states(row, p.FIELD)[-1].key()[0]
                v = 0
                for x, y in zip(c, reversed(row)):
                    v ^= p.FIELD.mul(x, y)
                extra.extend([(*row, v), (*row, v ^ int(rng.integers(1, 4096)))])
            yield label, extra
    yield "uniform", [tuple(map(int, row)) for row in rng.integers(0, 4096, (4096, 8))]


def reference(rows):
    rng = np.random.default_rng(43780)
    words = rng.integers(0, 4096, (len(rows), 70), dtype=np.uint16)
    words[:, :8] = rows
    raw = np.zeros((900, len(rows)), dtype=bool)
    raw[:840] = ((words[:, :, None] >> np.arange(12)) & 1).reshape(len(rows), 840).T
    target = raw.copy()
    counts = {}
    for i, row in enumerate(rows):
        states = p.exp407.bm.bm_prefix_states(row, p.FIELD)
        c, backup, length, shift, last = states[-1].key()
        b1, b2, b3 = list(backup) + [0] * (3 - len(backup))
        for pos, value in enumerate(list(c) + [0] * (8 - len(c))):
            target[12*pos:12*pos+12, i] = (value >> np.arange(12)) & 1
        for start, value in ((840, b1), (852, last), (870, b2), (882, b3)):
            target[start:start+12, i] = (value >> np.arange(12)) & 1
        target[864:867, i] = (length >> np.arange(3)) & 1
        target[867:870, i] = (shift >> np.arange(3)) & 1
        target[898, i] = length >> 3
        target[899, i] = shift >> 3
        key = f"{states[-2].key()[2:4]} -> {(length, shift)}"
        counts[key] = counts.get(key, 0) + 1
    return raw, target, counts


if __name__ == "__main__":
    seventh.check(build() + update8(), panels(), 900, reference, "state8", out=OUT)
