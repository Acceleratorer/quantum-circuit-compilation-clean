"""Decode all seven BM signatures and erase branch tags."""
import json
import sys
from pathlib import Path

import numpy as np

OUT = Path(__file__).resolve().parent
sys.path.insert(0, str(OUT.parent / "exp-430-parked-decoder"))
from compose import audit, km, p, sim


def protect():
    # L odd means C4=0. Move the two bits needed globally by Exp-427
    # into that empty word. The p2 output has even L so it is untouched.
    b = km.CircuitBuilder()
    q = list(b.alloc_qubits(78))
    b.cswap(q[72], q[31], q[36])
    b.cswap(q[72], q[33], q[37])
    return b.finish_circuit()


def normalize(b, q, words, multiply, lift, invert, erase):
    last = km.array(q[60:72])
    # Clear the all-zero sentinel and the duplicated p3 fourth word.
    b.ccx(q[77], q[75], last[0])
    for x, y in zip(words[3], last):
        b.ccx(q[74], x, y)

    # Move signatures through unused vertices of the six-bit flag cube.
    # p3 -> (0,7), p0 -> (0,1), p1 -> (0,3). p4 retains (0,5).
    for path in ((12, 44, 60, 56), (33, 41, 9, 8), (11, 27, 25, 24)):
        for src, dst in zip(path, path[1:]):
            bit = (src ^ dst).bit_length() - 1
            controls = [(q[72+i], src >> i & 1) for i in range(6) if i != bit]
            p.exp415.mcx_pattern(b, controls, q[72+bit], q[:4])

    # Only p1 has backup=r. A common clean wire then supports HMR.
    flag = q[74]
    ctrl = [(q[73], 0), (q[77], 0), (q[75], 1)]
    def toggle(pattern):
        p.exp415.mcx_pattern(b, pattern, flag, q[:4])

    p1 = ctrl + [(q[76], 1)]
    toggle(p1)
    for x, y in zip(words[0], q[48:60]):
        b.ccx(flag, x, y)
    pool = p.exp411.ScratchPool(b, km.array(q[12:24] + q[36:48] + q[49:60]))
    cb = lift(b, flag, pool, q[48], q)
    inv = invert(cb, words[2])
    temp = cb.alloc_qubits(12)
    multiply(b, last, inv, temp, flag, q[48])
    b.cswap(flag, last, temp)
    multiply(b, last, words[2], temp, flag, q[48])
    cb.free(temp)
    erase(cb, words[2], inv)
    pool.assert_released()
    b.cswap(flag, words[2], words[3])
    toggle(p1)

    # Both first-pivot exceptional classes use (a,r,r^2,r^3+w).
    toggle(ctrl)
    b.cswap(flag, words[0], words[1])
    b.cswap(flag, last, words[0])
    for i, col in enumerate(p.ar.square_columns(12)):
        for j in p.ar.bits(col):
            b.ccx(flag, words[1][i], words[2][j])
    multiply(b, words[1], words[2], words[3], flag, q[48])
    toggle(ctrl)


def clear_tags(b, q, words):
    # Leading zero tests recover the three zero-first-word cases.
    a, r, t, u = words
    za, zr, zt = q[48:51]
    ladder = km.array(q[51:62])
    tests = list(zip(words[:3], (za, zr, zt)))
    for word, flag in tests:
        p.exp406.pivot.zero_xor(b, word, flag, ladder)
    # p3 has nonzero final word, while p4 is the zero prefix.
    p.exp406.pivot.zero_xor(b, u, q[62], ladder)
    b.cx(q[77], q[76])
    b.ccx(q[77], q[62], q[76])
    p.exp406.pivot.zero_xor(b, u, q[62], ladder)
    b.cx(q[73], q[76])
    b.cx(q[77], q[73])
    b.cx(za, q[73])
    b.cx(q[77], q[72])
    b.ccx(za, zr, q[72])
    b.cx(za, q[75])
    b.ccx(za, zr, q[75])
    b.cx(q[77], q[75])
    b.ccx(za, zr, q[62])
    b.ccx(q[62], zt, q[77])
    b.ccx(za, zr, q[62])
    for word, flag in reversed(tests):
        p.exp406.pivot.zero_xor(b, word, flag, ladder)

    # On a != 0, D = a*t + r^2 vanishes for p0 and p1.
    # E = a*u + r*t also vanishes for p0, so q76 marks D=0 and E!=0.
    product = km.array(q[48:60])
    ladder = km.array(q[60:71])
    spare, first_zero, d, e = q[71:75]

    def mul(x, y):
        for mask, out in p.ar.tensor(12):
            bits = list(p.ar.bits(mask))
            i = bits[0]
            for j in bits[1:]:
                b.cx(x[j], x[i])
                b.cx(y[j], y[i])
            b.ccx(x[i], y[i], spare)
            for k in p.ar.bits(out):
                b.cx(spare, product[k])
            b.ccx(x[i], y[i], spare)
            for j in reversed(bits[1:]):
                b.cx(y[j], y[i])
                b.cx(x[j], x[i])

    def det(flag, left, right):
        for step in range(2):
            mul(a, left)
            if right is None:
                for i, col in enumerate(p.ar.square_columns(12)):
                    for j in p.ar.bits(col):
                        b.cx(r[i], product[j])
            else:
                mul(r, right)
            if step == 0:
                p.exp406.pivot.zero_xor(b, product, flag, ladder)

    p.exp406.pivot.zero_xor(b, a, first_zero, ladder)
    det(d, t, None)
    det(e, u, t)
    b.x(first_zero)
    b.ccx(first_zero, d, q[75])
    b.ccx(first_zero, d, q[77])
    b.x(e)
    b.ccx(q[77], e, q[76])
    b.x(e)
    b.ccx(first_zero, d, q[77])
    b.x(first_zero)
    det(e, u, t)
    det(d, t, None)
    p.exp406.pivot.zero_xor(b, a, first_zero, ladder)


def build_tail(*, multiply=p.exp406.controlled_mul_xor,
               lift=p.DirtySerialHMRControlledBuilder, scale=None,
               invert=p.ar.inverse, erase=p.division.erase_inverse_releasing):
    b = km.CircuitBuilder()
    q = list(b.alloc_qubits(78))
    words = [km.array(q[i:i+12]) for i in range(0, 48, 12)]
    normalize(b, q, words, multiply, lift, invert, erase)
    clean, selector = q[72], q[74]

    def toggle_clean():
        # Among residual signatures only (3,2) has the low L bit set.
        b.x(q[75])
        b.ccx(q[73], q[75], clean)
        b.x(q[75])

    def toggle_selector():
        # Only p3 and p4 already contain final words.
        b.x(selector)
        b.cx(q[77], selector)

    # Convert (2,3) and (3,2) to the same normalized layout as p2.
    # (3,2) has C3=last and needs C1 in the final ratio position.
    last = km.array(q[60:72])
    for x, y in zip(last, words[2]):
        b.ccx(clean, x, y)
    b.cswap(clean, words[0], words[1])
    for i, col in enumerate(p.ar.square_columns(12)):
        for j in p.ar.bits(col):
            b.ccx(q[73], words[0][i], words[1][j])
    b.cswap(q[73], words[1], words[3])
    b.cswap(q[73], words[0], words[2])
    b.cswap(q[73], last, words[0])
    toggle_clean()
    toggle_selector()
    pool = p.exp411.ScratchPool(b, km.array(q[48:72]))
    if scale is not None:
        scale(b, words, pool, selector, clean)
    else:
        controlled = p.DirtySerialHMRControlledBuilder(b, selector, pool, clean, q)
        a = words[0]
        inv = p.ar.inverse(controlled, a)
        tmp = controlled.alloc_qubits(12)
        for ratio in words[1:]:
            p.exp406.controlled_mul_xor(b, a, ratio, tmp, selector, clean)
            b.cswap(selector, tmp, ratio)
            p.exp406.controlled_mul_xor(b, inv, ratio, tmp, selector, clean)
        controlled.free(tmp)
        p.division.erase_inverse_releasing(controlled, a, inv)
    pool.assert_released()
    toggle_selector()
    toggle_clean()
    b.cswap(q[73], words[0], words[1])
    b.cswap(clean, words[1], words[2])
    clear_tags(b, q, words)
    return b.finish_circuit(), pool.peak


def holdout(c, excluded, seed, size):
    import random
    rng = random.Random(seed)
    rows = []
    seen = set(map(tuple, excluded))
    mul = p.FIELD.mul
    while len(rows) < size:
        a, r, t, u = [rng.randrange(1, 4096) for _ in range(4)]
        s = mul(r, r)
        candidates = [(a, mul(a, r), mul(a, s), mul(a, mul(r, s))),
                      (a, mul(a, r), mul(a, s), u), (a, r, t, u),
                      (0, a, t, u), (0, 0, a, u), (0, 0, 0, a)]
        if seed != 4312027:
            candidates.extend([(a, 0, t, u), (a, r, 0, u), (a, r, t, 0),
                               (a, 0, 0, u), (0, a, 0, u), (0, 0, a, 0),
                               (a, 0, 0, 0), (0, a, 0, 0)])
        for row in candidates:
            if row not in seen and len(rows) < size:
                seen.add(row)
                rows.append(row)
    states = [p.exp407.bm.bm_prefix_states(row, p.FIELD)[-1].key() for row in rows]
    words, added = map(np.asarray, zip(*(p.exp407.state_register(s) for s in states)))
    w, a, phase, _ = sim.simulate(km, p.exp407, c, words, added, seed)
    bad = (w != np.asarray(rows)).any(1) | a.any(1)
    results = {}
    for sig in sorted(set(s[2:4] for s in states)):
        mask = np.array([s[2:4] == sig for s in states])
        results[str(sig)] = dict(rows=int(mask.sum()), value_errors=int(bad[mask].sum()),
                                 phase_errors=int(phase[mask].sum()))
    if bad.any() or phase.any():
        raise ValueError(results)
    return results, rows


def main():
    source, digest = audit.KMB_SOURCES["p2"]
    if audit.sha256(source) != digest:
        raise ValueError("Exp-427 hash mismatch")
    d = p.prepare_corpus()
    expected = np.asarray(d["prefixes"], dtype=np.uint16)
    aux = np.zeros_like(d["input_added"])
    assert len(expected) == 768
    tail, peak = build_tail()
    path = OUT / "prefix.kmb"
    (protect() + km.Circuit.from_file(source, format="kmb") + protect() + tail).to_file(path, format="kmb")
    c = km.Circuit.from_file(path, format="kmb")
    assert c.num_qubits == 78
    result = dict(parent=digest, sha256=audit.sha256(path), qubits=c.num_qubits,
                  peak_pool=peak, prefixes=len(expected), residual=0,
                  static=int(c.operation_statistics().num_toffoli_like),
                  tail_static=int(tail.operation_statistics().num_toffoli_like), panels=[])
    for seed in (431, 20270101, 263):
        w, a, phase, paid = sim.simulate(km, p.exp407, c, d["input_words"], d["input_added"], seed)
        bad = np.flatnonzero((w != expected).any(1) | (a != aux).any(1))
        if len(bad) or phase.any():
            raise ValueError((bad[:10], np.flatnonzero(phase)[:10]))
        result["panels"].append(dict(seed=seed, rows=len(w), value_errors=len(bad),
                                     phase_errors=int(phase.sum()), mean_toffolis=paid/len(w)))
    result["development_4312027"], seen = holdout(c, expected, 4312027, 1536)
    result["holdout_4312028"], _ = holdout(c, list(expected) + seen, 4312028, 4096)
    print(result["sha256"], result["static"], result["holdout_4312028"])
    (OUT / "result.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
