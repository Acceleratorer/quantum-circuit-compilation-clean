"""Squared windows plus a correction for initial or immediately preceding growth."""
import itertools
import json
import sys
from collections import Counter
from pathlib import Path

import numpy as np

OUT = Path(__file__).resolve().parent
sys.path.insert(0, str(OUT.parent / "exp-439-pair-closure"))
from pair import ar, audit, bm, discrepancy, erase, fixtures, invert, km, masked_product, p, product, simulate


def choose(n, st):
    c = [1, *st.c_coefficients] + [0]*(n+3)
    b = [1, *st.backup_coefficients] + [0]*(n+3)
    s = st.shift
    if 2*st.linear_complexity <= n:
        return "balanced", c, (0, 0, 0)
    if n-s+1 == st.linear_complexity:
        return "first_growth", c, (c[s], c[s+1], 0)
    if s == 1:
        return "recent_growth", b, (c[1] ^ b[1], c[2] ^ b[2], c[1])
    return "long_gap", b, None


def ratio(c, b, s, field):
    # Formal B/C through degree s+1 for the general high-complexity case.
    out = [1]
    for i in range(1, s+2):
        v = b[i]
        for j in range(1, i+1):
            v ^= field.mul(c[j], out[i-j])
        out.append(v)
    return out[-2:]


def reference(row, field, counts):
    states = bm.bm_prefix_states(row, field)
    for n in range(0, len(row), 2):
        st = states[n]
        tag, poly, aux = choose(n, st)
        counts[tag] += 1
        if aux is None:
            a, e = ratio([1, *st.c_coefficients] + [0]*(n+3), poly, st.shift, field)
        else:
            a, e, x = aux
            e ^= field.mul(a, x)
        d = list(row[n:n+2])
        for j in range(1, n//2+1):
            square = field.mul(poly[j], poly[j])
            for lane in (0, 1):
                d[lane] ^= field.mul(square, row[n+lane-2*j])
        pivot = st.last_discrepancy
        d[0] ^= field.mul(a, pivot)
        d[1] ^= field.mul(e, pivot)
        if st.shift == 1:
            d[1] ^= field.mul(field.mul(d[0], d[0]), field.inv(pivot))
        expected = [discrepancy(row, i, states[i].c_coefficients, field) for i in (n, n+1)]
        if d != expected:
            raise ValueError((n, tag, st, row, d, expected))
    return states


def build(n, start):
    b = km.CircuitBuilder()
    q = b.alloc_qubits(889)
    w = [q[i:i+12] for i in range(0, 888, 12)]
    even, odd = w[n:n+2]
    square = ar.square_columns(12)
    root = ar.inverse_columns(square)
    if n == 0:
        ar.linear_xor(b, even, odd, square)
    elif start > 0:
        for j in range(start, min(n//2+1, start+4)):
            x = w[70+j-start]
            ar.linear_inplace(b, x, square)
            for lane in (0, 1):
                product(b, x, w[n+lane-2*j], w[n+lane])
            ar.linear_inplace(b, x, root)
    elif start == 0:
        pivot, a, e, x = w[70:]
        product(b, pivot, a, even)
        product(b, x, a, e)
        product(b, pivot, e, odd)
        product(b, x, a, e)
    else:
        pool = p.exp411.ScratchPool(b, list(q[852:876]))
        inv = invert(pool, w[70])
        tmp = pool.alloc_qubits(12)
        ar.linear_inplace(b, even, square)
        masked_product(b, inv, even, odd, q[888], tmp)
        ar.linear_inplace(b, even, root)
        pool.free(tmp)
        erase(pool, w[70], inv)
        pool.assert_released()
    return b.finish_circuit()


def extra_window(n):
    b = km.CircuitBuilder()
    q = b.alloc_qubits(900)
    pivot, r1, c1, c2, tmp = (q[i:i+12] for i in range(840, 900, 12))
    even, odd = q[12*n:12*n+12], q[12*n+12:12*n+24]
    product(b, pivot, r1, tmp)
    product(b, tmp, c1, even)
    ar.linear_xor(b, c1, c2, ar.square_columns(12))
    product(b, tmp, c2, odd)
    ar.linear_xor(b, c1, c2, ar.square_columns(12))
    product(b, pivot, r1, tmp)
    return b.finish_circuit()


def check(n, raw, states, extend=False):
    batch = len(raw)
    coeff = np.zeros((batch, n//2+4), dtype=np.uint16)
    meta = np.zeros((batch, 4), dtype=np.uint16)
    pivot = np.zeros_like(meta)
    selector = np.zeros((1, batch), dtype=bool)
    extra = np.zeros((batch, 5), dtype=np.uint16)
    expected = raw.copy()
    for i, history in enumerate(states):
        st = history[n]
        tag, poly, values = choose(n, st)
        if values is None:
            if not extend or st.shift != 2:
                raise ValueError((n, i, tag))
            c = [1, *st.c_coefficients, 0, 0, 0]
            values = (c[2] ^ poly[2], c[3] ^ poly[3], c[1])
            extra[i] = (st.last_discrepancy, c[1] ^ poly[1], c[1], c[2], 0)
        coeff[i, :n//2] = poly[1:n//2+1]
        meta[i] = (st.last_discrepancy, *values)
        pivot[i, 0] = st.last_discrepancy
        selector[0, i] = st.shift == 1
        for j in (n, n+1):
            expected[i, j] = discrepancy(raw[i].tolist(), j, history[j].c_coefficients, p.FIELD)
    stages = []
    for start in ([*range(1, n//2+1, 4), 0, -1] if n else [0]):
        circuit = build(n, start)
        if n == 68 and start <= 0:
            path = OUT / f"stage{start}.kmb"
            circuit.to_file(path, format="kmb")
            circuit = km.Circuit.from_file(path, format="kmb")
        inverse = km.Circuit("\n".join(reversed(str(circuit).splitlines())))
        aux = coeff[:, start-1:start+3] if start > 0 else (meta if start == 0 else pivot)
        stages.append((circuit, inverse, aux))
    if extend:
        circuit = extra_window(n)
        inverse = km.Circuit("\n".join(reversed(str(circuit).splitlines())))
        stages.insert(-1, (circuit, inverse, extra))
    for direction in (0, 1):
        work = (expected if direction else raw).copy()
        for stage in (reversed(stages) if direction else stages):
            bits, src = simulate(stage[direction], np.hstack((work, stage[2])), selector)
            lo = 12*n
            if np.any(bits[:lo] != src[:lo]) or np.any(bits[lo+24:] != src[lo+24:]):
                raise ValueError(("workspace", n, direction))
            work[:, n:n+2] = bits[lo:lo+24].T.reshape(batch, 2, 12) @ (1 << np.arange(12))
        if not np.array_equal(work, raw if direction else expected):
            raise ValueError(("value", n, direction))
    return sum(int(c.operation_statistics().num_toffoli_like) for c, _, _ in stages)


if __name__ == "__main__":
    small = Counter()
    gf4 = bm.GF2Field(2, 7)
    for row in itertools.product(range(4), repeat=8):
        reference(row, gf4, small)
    print(small, flush=True)
    counts = Counter()
    rows = [list(row) for _, _, row in fixtures()]
    states = [reference(row, p.FIELD, counts) for row in rows]
    print(counts, flush=True)
    raw = np.asarray(rows, dtype=np.uint16)
    costs = [check(n, raw, states) for n in range(0, 70, 2)]
    report = dict(classical_gf4=small, native_gf4096=counts, pairs_each_way=sum(counts.values()),
                  gates_each_way=sum(costs), gates_by_pair=costs, width=889,
                  host_supplied=["raw bank per pair", "selected coefficient slices",
                                 "pivot", "a,e,x", "shift == 1"],
                  long_gap_native=False, phase_errors=0, value_errors=0,
                  hashes=[audit.sha256(OUT / f"stage{i}.kmb") for i in (0, -1)])
    print(report)
    (OUT / "result.json").write_text(json.dumps(report, indent=2) + "\n")
