"""Two BM discrepancies from one incoming polynomial, even after late growth."""
import itertools
import json
from pathlib import Path
import sys

import numpy as np

OUT = Path(__file__).resolve().parent
sys.path.insert(0, str(OUT.parent / "exp-436-shared-feedback"))
from shared import ar, audit, bm, discrepancy, fixtures, km, p
from window import words_to_bits
from encoder import erase, invert, masked_product, product


def tail(row, n, state, field):
    c = state.c_coefficients
    d = discrepancy(row, n, c, field)
    next_d = discrepancy(row, n+1, c, field)
    if c:
        next_d ^= field.mul(c[0], d)
    if state.shift == 1:
        next_d ^= field.mul(field.mul(d, d), field.inv(state.last_discrepancy))
    return d, next_d


def classical(row, field):
    states = bm.bm_prefix_states(row, field)
    for n in range(0, len(row), 2):
        actual = tail(row, n, states[n], field)
        expected = tuple(discrepancy(row, j, states[j].c_coefficients, field)
                         for j in (n, n+1))
        if actual != expected:
            raise ValueError((n, row, actual, expected))
    return states


def build(n, start, factor=False):
    b = km.CircuitBuilder()
    q = b.alloc_qubits(889)
    words = [q[i:i+12] for i in range(0, 888, 12)]
    even, odd = words[n:n+2]
    if start:
        for j in range(start, min(n+1, start+4)):
            c = words[70+j-start]
            # j=1 needs the original even word before its first modification.
            product(b, c, words[n+1-j], odd)
            product(b, c, words[n-j], even)
    else:
        c1, last = words[70:72]
        product(b, c1, even, odd)
        pool = p.exp411.ScratchPool(b, list(q[864:888]))
        inv = invert(pool, last)
        tmp = pool.alloc_qubits(12)
        square = ar.square_columns(12)
        ar.linear_inplace(b, even, square)
        masked_product(b, inv, even, odd, q[888], tmp)
        ar.linear_inplace(b, even, ar.inverse_columns(square))
        if factor:
            # d0 -> f0 while the reciprocal is live. Clear old d0 via f0*last.
            product(b, even, inv, tmp)
            b.swap(even, tmp)
            product(b, even, last, tmp)
        pool.free(tmp)
        erase(pool, last, inv)
        pool.assert_released()
    return b.finish_circuit()


def simulate(circuit, data, selector):
    sim = km.Simulator(batch_size=len(data), seed=439, debug_print=False, counting_operations=True)
    sim.use_same_registers_as(circuit)
    wires = km.array([km.q(i) for i in range(circuit.num_qubits)])
    src = np.vstack((words_to_bits(data), selector))[:len(wires)]
    sim.write_across_shots(wires, src)
    sim.do(circuit)
    bits = np.asarray(sim.read_across_shots(wires))
    if sim.operation_statistics().num_toffoli_like != len(data)*circuit.operation_statistics().num_toffoli_like:
        raise ValueError("count")
    if np.any(sim.read_phase_flipped_across_shots()):
        raise ValueError("phase")
    return bits, src


def check_pair(n, raw, states, factor=False):
    batch = len(raw)
    coeff = np.zeros((batch, n+4), dtype=np.uint16)
    meta = np.zeros((batch, 4), dtype=np.uint16)
    expected = raw.copy()
    shift_one = np.zeros((1, batch), dtype=bool)
    high = 0
    for i, history in enumerate(states):
        st = history[n]
        c = st.c_coefficients
        coeff[i, :len(c)] = c
        meta[i, :2] = (c[0] if c else 0, st.last_discrepancy)
        shift_one[0, i] = st.shift == 1
        high += 2*st.linear_complexity > n
        for j in (n, n+1):
            expected[i, j] = discrepancy(raw[i].tolist(), j, history[j].c_coefficients, p.FIELD)
        if factor:
            expected[i, n] = p.FIELD.mul(int(expected[i, n]), p.FIELD.inv(st.last_discrepancy))
    stages = []
    for start in [*range(1, n+1, 4), 0]:
        circuit = build(n, start, factor)
        if n == 68 and start == 0:
            path = OUT / ("factor.kmb" if factor else "closure.kmb")
            circuit.to_file(path, format="kmb")
            circuit = km.Circuit.from_file(path, format="kmb")
        inverse = km.Circuit("\n".join(reversed(str(circuit).splitlines())))
        aux = coeff[:, start-1:start+3] if start else meta
        stages.append((circuit, inverse, aux))
    for direction in (0, 1):
        work = (expected if direction else raw).copy()
        for stage in (reversed(stages) if direction else stages):
            bits, src = simulate(stage[direction], np.hstack((work, stage[2])), shift_one)
            lo = 12*n
            if np.any(bits[:lo] != src[:lo]) or np.any(bits[lo+24:] != src[lo+24:]):
                raise ValueError(("workspace", n, direction))
            work[:, n:n+2] = bits[lo:lo+24].T.reshape(batch, 2, 12) @ (1 << np.arange(12))
        if not np.array_equal(work, raw if direction else expected):
            raise ValueError(("value", n, direction))
    costs = [int(c.operation_statistics().num_toffoli_like) for c, _, _ in stages]
    return dict(n=n, high=int(high), windows=len(costs), closure=costs[-1],
                gates=sum(costs), width=max(c.num_qubits for c, _, _ in stages))


if __name__ == "__main__":
    field = bm.GF2Field(2, 7)
    for row in itertools.product(range(4), repeat=8):
        classical(row, field)
    print("GF4 passed", flush=True)
    rows = [list(row) for _, _, row in fixtures()]
    states = [classical(row, p.FIELD) for row in rows]
    raw = np.asarray(rows, dtype=np.uint16)
    def measure(factor):
        steps = [check_pair(n, raw, states, factor) for n in range(0, 70, 2)]
        stem = "factor" if factor else "closure"
        report = dict(outputs=["f0" if factor else "d0", "d1"], gf4_classical_rows=4**8, native_rows=len(rows), pairs_each_way=len(rows)*35,
                      high_pairs=sum(s["high"] for s in steps), width=max(s["width"] for s in steps),
                      static_one_way=sum(s["gates"] for s in steps), phase_errors=0, value_errors=0,
                      host_supplied=["raw bank per pair", "C windows", "last", "shift == 1"],
                      closure_sha256=audit.sha256(OUT / (stem + ".kmb")), steps=steps)
        print({k:v for k,v in report.items() if k != "steps"})
        (OUT / ("factor.json" if factor else "result.json")).write_text(json.dumps(report, indent=2) + "\n")

    measure(False)
    measure(True)
