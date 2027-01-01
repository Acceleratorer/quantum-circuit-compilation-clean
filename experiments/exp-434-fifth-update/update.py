"""Reversible fifth and sixth BM update on the 70-word syndrome bank."""
import json
import sys
from pathlib import Path

OUT = Path(__file__).resolve().parent
PREV = OUT.parent / "exp-433-bm-encoder"
sys.path.insert(0, str(PREV))
from encoder import masked_product, routed_scale, audit, erase, invert, km, multiply, p, product


def update(correction=None, *, sixth=False, routed=False):
    b = km.CircuitBuilder()
    q = b.alloc_qubits(898)
    c1, c2, c3, c4, f = (q[i:i+12] for i in range(0, 60, 12))
    c5 = f
    if sixth:
        f = q[60:72]
    r, last, b2 = q[840:852], q[852:864], q[870:882]
    l0, l1, l2, s0, s1, s2 = q[864:870]
    grow, history, flag, scratch = q[894:898]
    workspace = list(c5) + list(q[882:894]) if sixth else q[870:894]
    pool = p.exp411.ScratchPool(b, workspace)

    def match(pattern, dst):
        p.exp415.mcx_pattern(b, pattern, dst, q[72:77])

    def copy_if(control, x, y):
        for a, z in zip(x, y, strict=True):
            b.ccx(control, a, z)

    def zero(x, dst):
        p.exp406.pivot.zero_xor(b, x, dst, q[882:893])

    if sixth:
        # C5 is zero except at L=5, where it equals last.
        b.ccx(l2, l0, flag)
        copy_if(flag, last, c5)
        b.ccx(l2, l0, flag)

    # d -> f=d/last. The previous discrepancy is always nonzero.
    inv = invert(pool, last)
    tmp = pool.alloc_qubits(12)
    product(b, f, inv, tmp)
    b.swap(f, tmp)
    product(b, f, last, tmp)
    pool.free(tmp)
    erase(pool, last, inv)
    if correction is not None:
        correction(b, q)

    # grow iff f != 0 and L <= 2. Retain one bit for the two L=2 cases.
    zero(f, flag)
    b.ccx(l0, l1, scratch)
    match([(flag, 0), (l2, 0), (scratch, 0)], grow)
    b.ccx(l0, l1, scratch)
    zero(f, flag)
    match([(grow, 1), (l1, 1), (s0, int(sixth))], history)

    # On growth, last becomes d and the old B1 contributes f*B1 to the next coefficient.
    inv = invert(pool, f)
    tmp = pool.alloc_qubits(12)
    for word in (last, r):
        if routed:
            routed_scale(b, word, f, inv, tmp, grow)
            continue
        multiply(b, word, f, tmp, grow, scratch)
        b.cswap(grow, word, tmp)
        multiply(b, word, inv, tmp, grow, scratch)
    pool.free(tmp)
    erase(pool, f, inv)
    pool.assert_released()

    def conditional(x, y, dst):
        if routed:
            masked_product(b, x, y, dst, flag, q[882:894])
        else:
            multiply(b, x, y, dst, flag, scratch)

    b.cswap(grow, r, c4 if sixth else c3)
    copy_if(grow, c1, r)
    copy_if(grow, c2, b2)

    # Shift 1 has C1=B1 and can have a nonconstant backup.
    # In the fifth update, shift 2 has C2=0 for L=3, or C2=B2 before a growing L=2 update.
    # A non-growing L=2 has f=0, so leave its old C2 intact.
    def shift(k):
        return [(wire, (k >> j) & 1) for j, wire in enumerate((s0, s1, s2))]

    match(shift(1), flag)
    conditional(f, r, c2)
    if sixth:
        conditional(f, b2, c3)
    copy_if(flag, f, c1)
    copy_if(flag, c1, f)
    copy_if(flag, r, f)
    match(shift(1), flag)

    if sixth:
        # At shift two, the old C2 is (C1 + B1)*B1.
        match(shift(2), flag)
        conditional(f, r, c3)
        copy_if(flag, f, c2)
        copy_if(flag, c2, f)
        b.cx(r, c1)
        conditional(c1, r, f)
        b.cx(r, c1)
        match(shift(2), flag)

        # At shift three, C3 was last for L=3 and zero for L=2.
        match(shift(3), flag)
        copy_if(flag, f, c3)
        copy_if(flag, c3, f)
        b.ccx(flag, l0, scratch)
        copy_if(scratch, last, f)
        b.ccx(flag, l0, scratch)
        match(shift(3), flag)
        for k, word in ((4, c4), (5, c5)):
            match(shift(k), flag)
            b.cswap(flag, f, word)
            match(shift(k), flag)
        # Shift six leaves f in C6.
    else:
        second = shift(2) + [(l0, 1)]
        match(second, flag)
        b.cx(history, flag)
        copy_if(flag, f, c2)
        copy_if(flag, c2, f)
        copy_if(flag, b2, f)
        b.cx(history, flag)
        match(second, flag)

        for k, word in ((3, c3), (4, c4)):
            match(shift(k), flag)
            b.cswap(flag, f, word)
            match(shift(k), flag)
        # Shift 5 already holds f as the new C5.

    # Non-growth increments shift. Growth resets it to one and maps L to 5-L or 6-L.
    match([(grow, 0), (s0, 1), (s1, 1)], s2)
    match([(grow, 0), (s0, 1)], s1)
    match([(grow, 0)], s0)
    if sixth:
        b.cx(grow, s2)
        b.cx(history, s2)
        match([(grow, 1), (l0, 0), (l1, 0)], s1)
        b.cx(history, s1)
        match([(grow, 1), (l0, 0)], s0)
        b.cx(history, s0)
        b.cx(grow, l2)
        match([(grow, 1), (l0, 0)], l1)
        # Of the two paths to (4,1), only old (2,3) has C3 nonzero.
        zero(c3, flag)
        match([(grow, 1), (l0, 0), (l1, 0), (flag, 0)], history)
        zero(c3, flag)
        match([(l2, 1), (l0, 1), (s1, 1)], flag)
        copy_if(flag, last, c5)
        match([(l2, 1), (l0, 1), (s1, 1)], flag)
    else:
        match([(grow, 1), (l1, 0)], s2)
        b.ccx(grow, l1, s1)
        b.ccx(grow, l0, s0)
        b.cx(history, s0)
        match([(grow, 1), (l1, 0)], l2)
        b.cx(grow, l0)

        # Only a growing (2,2) ends at (3,1) with C2+B2 nonzero.
        b.cx(b2, c2)
        zero(c2, flag)
        match([(grow, 1), (l1, 1), (flag, 0)], history)
        zero(c2, flag)
        b.cx(b2, c2)
    match(shift(1), grow)
    return b.finish_circuit()


def build(fused=False):
    if fused:
        from sixth import initial_bank, correction
        stage = update(correction)
        return initial_bank() + stage, stage
    source = PREV / "bank_encoder.kmb"
    digest = json.loads((PREV / "bank.json").read_text())["encoder"]["sha256"]
    if audit.sha256(source) != digest:
        raise ValueError("bank hash mismatch")
    initial = km.Circuit.from_file(source, format="kmb")
    stage = update()
    lines = str(stage).splitlines()
    if any(line.split()[0] not in {"X", "CX", "CCX", "CSWAP", "SWAP"} for line in lines):
        raise ValueError("update is not a permutation")
    return initial + stage, stage
