"""Update the prior six-symbol state with d6 from the seventh word."""
from seventh import km, p, multiply, product, build, check, verify
from encoder import masked_product, routed_scale, invert, erase
import itertools
import numpy as np


def update7(correction=None, *, routed=False):
    b = km.CircuitBuilder()
    q = b.alloc_qubits(900)
    c1, c2, c3, c4, c5, c6, f = (q[i:i+12] for i in range(0, 84, 12))
    r, last, b2, b3 = q[840:852], q[852:864], q[870:882], q[882:894]
    l0, l1, l2, s0, s1, s2 = q[864:870]
    grow, h2, flag, spare, h3, h4 = q[894:900]
    pool = p.exp411.ScratchPool(b, list(c6) + list(b3))

    def match(pattern, dst):
        p.exp415.mcx_pattern(b, pattern, dst, q[84:90])

    def shift(k):
        return [(wire, (k >> j) & 1) for j, wire in enumerate((s0, s1, s2))]

    def copy(control, x, y):
        for a, z in zip(x, y, strict=True):
            b.ccx(control, a, z)

    def zero(x):
        p.exp406.pivot.zero_xor(b, x, flag, c6[:11])

    # C6 duplicates last at L=6 and is otherwise zero.
    b.ccx(l2, l1, flag)
    copy(flag, last, c6)
    b.ccx(l2, l1, flag)
    inv = invert(pool, last)
    tmp = pool.alloc_qubits(12)
    product(b, f, inv, tmp)
    b.swap(f, tmp)
    product(b, f, last, tmp)
    pool.free(tmp)
    erase(pool, last, inv)
    if correction is not None:
        correction(b, q)
    zero(f)
    match([(l2, 0), (flag, 0)], grow)
    zero(f)
    match([(grow, 1), *shift(2)], h2)
    match([(grow, 1), *shift(3)], h3)
    match([(grow, 1), (l0, 0), *shift(4)], h4)

    # Consume the old B in place while the inverse is still live.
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
            masked_product(b, x, y, dst, flag, c6)
        else:
            multiply(b, x, y, dst, flag, spare)


    # B2 can be nonzero on growth only at (3,2).
    copy(grow, c3, b3)
    b.cswap(grow, b2, c4)
    copy(grow, c2, b2)
    copy(h2, b3, c3)
    b.cswap(h2, r, c3)
    copy(h2, b3, c3)
    b.cswap(h3, r, c4)
    b.cswap(h4, r, c5)
    copy(grow, c1, r)

    match(shift(1), flag)
    conditional(f, r, c2)
    conditional(f, b2, c3)
    copy(flag, f, c1)
    copy(flag, c1, f)
    copy(flag, r, f)
    match(shift(1), flag)

    # At high L and shift two, C2=(C1+B1)*B1 before the update.
    high2 = [(l2, 1), *shift(2)]
    match(high2, flag)
    conditional(f, r, c3)
    copy(flag, f, c2)
    copy(flag, c2, f)
    b.cx(r, c1)
    conditional(c1, r, f)
    b.cx(r, c1)
    match(high2, flag)
    copy(h2, f, c2)
    copy(h2, c2, f)
    copy(h2, b2, f)

    high3 = [(l2, 1), *shift(3)]
    match(high3, flag)
    b.cswap(flag, f, c3)
    match(high3, flag)
    copy(h3, f, c3)
    copy(h3, c3, f)
    copy(h3, b3, f)
    for k, word in ((4, c4), (5, c5)):
        match(shift(k), flag)
        b.cswap(flag, f, word)
        match(shift(k), flag)

    # Increment modulo eight on non-growth. On growth reset shift to
    # one and replace L by 7-L. The three histories resolve old shifts.
    match([(grow, 0), (s0, 1), (s1, 1)], s2)
    match([(grow, 0), (s0, 1)], s1)
    match([(grow, 0)], s0)
    b.cx(grow, s2)
    match([(grow, 1), (l1, 0)], s1)
    b.ccx(grow, l0, s0)
    for h in (h2, h3):
        b.cx(h, s2)
        b.cx(h, s1)
    b.cx(h3, s0)
    b.cx(h4, s0)
    for x in (l0, l1, l2):
        b.cx(grow, x)

    # New (4,1) came from shifts 2,3,4 in order of first difference.
    b.cx(b3, c3)
    zero(c3)
    match([(grow, 1), (l0, 0), (l1, 0), (h2, 0), (flag, 0)], h3)
    zero(c3)
    b.cx(b3, c3)
    b.cx(b2, c2)
    zero(c2)
    match([(grow, 1), (l0, 0), (l1, 0), (flag, 0)], h2)
    zero(c2)
    b.cx(b2, c2)
    zero(c4)
    match([(grow, 1), (l0, 1), (l1, 0), (flag, 0)], h4)
    zero(c4)

    # Return C6 to its data role. Reuse h4 as the high shift bit.
    match([(l2, 1), (l1, 1), (l0, 0)], flag)
    b.ccx(flag, grow, spare)
    b.cswap(spare, f, c6)
    b.cx(flag, spare)
    copy(spare, last, c6)
    b.cx(flag, spare)
    b.ccx(flag, grow, spare)
    match([(l2, 1), (l1, 1), (l0, 0)], flag)
    match(shift(1), grow)
    match(shift(0), h4)
    return b.finish_circuit()


def panels():
    root = next(i for i in range(4096) if p.FIELD.mul(i, i) ^ i ^ 1 == 0)
    yield "embedded_gf4", list(itertools.product((0, 1, root, root ^ 1), repeat=7))
    rng = np.random.default_rng(4357)
    for label, rows in verify.panels(True):
        if label == "forced_discrepancies":
            extra = []
            for row in rows:
                c = p.exp407.bm.bm_prefix_states(row, p.FIELD)[-1].key()[0]
                v = 0
                for x, y in zip(c, reversed(row)):
                    v ^= p.FIELD.mul(x, y)
                extra.extend([(*row, v), (*row, v ^ int(rng.integers(1, 4096)))])
            yield label, extra
    yield "uniform", [tuple(map(int, row)) for row in rng.integers(0, 4096, (4096, 7))]


def reference(rows):
    rng = np.random.default_rng(43570)
    words = rng.integers(0, 4096, (len(rows), 70), dtype=np.uint16)
    words[:, :7] = rows
    raw = np.zeros((900, len(rows)), dtype=bool)
    raw[:840] = ((words[:, :, None] >> np.arange(12)) & 1).reshape(len(rows), 840).T
    target = raw.copy()
    counts = {}
    for i, row in enumerate(rows):
        states = p.exp407.bm.bm_prefix_states(row, p.FIELD)
        c, backup, length, shift, last = states[-1].key()
        b1, b2, b3 = list(backup) + [0] * (3 - len(backup))
        for pos, value in enumerate(list(c) + [0] * (7 - len(c))):
            target[12*pos:12*pos+12, i] = (value >> np.arange(12)) & 1
        for start, value in ((840, b1), (852, last), (870, b2), (882, b3)):
            target[start:start+12, i] = (value >> np.arange(12)) & 1
        target[864:867, i] = (length >> np.arange(3)) & 1
        target[867:870, i] = (shift >> np.arange(3)) & 1
        target[899, i] = shift >> 3
        key = f"{states[-2].key()[2:4]} -> {(length, shift)}"
        counts[key] = counts.get(key, 0) + 1
    return raw, target, counts


if __name__ == "__main__":
    check(build() + update7(), panels(), 900, reference, "state7")
