"""Fuse fifth-symbol feedback into the four-symbol permutation."""
import json
import random
import numpy as np

from encoder import OUT, p, km, prev, audit, ar, product, multiply, scale, build


def scale_feedback(b, words, pool, selector, clean, *, extra=None):
    nxt = b.alloc_qubits(12)
    a, _, t, u = words
    residual, odd = km.q(73), km.q(75)
    square = ar.square_columns(12)
    # At this boundary q72 is clean and the residuals have L bit 1.
    b.x(odd)
    b.ccx(residual, odd, clean)
    b.x(odd)
    b.cswap(clean, t, u)
    b.x(odd)
    b.ccx(residual, odd, clean)
    b.x(odd)
    # For (2,3), multiply a*t^2 by t instead of 1.
    tmp = pool.alloc_qubits(12)
    factor = pool.alloc_qubits(12)
    b.ccx(residual, odd, clean)
    b.x(factor[0])
    b.cx(clean, factor[0])
    for x, y in zip(t, factor):
        b.ccx(clean, x, y)
    ar.linear_inplace(b, t, square)
    product(b, a, t, tmp)
    product(b, tmp, factor, nxt)
    if extra is not None:
        extra(b, words, tmp, clean)
    product(b, a, t, tmp)
    ar.linear_inplace(b, t, ar.inverse_columns(square))
    for x, y in zip(t, factor):
        b.ccx(clean, x, y)
    b.cx(clean, factor[0])
    b.x(factor[0])
    b.ccx(residual, odd, clean)
    pool.free(tmp)
    pool.free(factor)
    b.x(odd)
    b.ccx(residual, odd, clean)
    b.x(odd)
    b.cswap(clean, t, u)
    b.x(odd)
    b.ccx(residual, odd, clean)
    b.x(odd)
    scale(b, words, pool, selector, clean)


def p2_feedback():
    b = km.CircuitBuilder()
    q = list(b.alloc_qubits(90))
    select = q[31]
    # Of the seven input signatures only p2 has L low bit zero,
    # shift low bit zero and shift middle bit one.
    pattern = [(q[72], 0), (q[75], 0), (q[76], 1)]
    p.exp415.mcx_pattern(b, pattern, select, q[12:15])
    square = ar.square_columns(12)
    ar.linear_inplace(b, q[:12], square)
    multiply(b, q[:12], q[60:72], q[78:], select, q[33])
    ar.linear_inplace(b, q[:12], ar.inverse_columns(square))
    p.exp415.mcx_pattern(b, pattern, select, q[12:15])
    return b.finish_circuit()


def main():
    data = p.prepare_corpus()
    enc, dec = build(data, scaling=scale_feedback, before_stage=p2_feedback())
    report = {}
    circuits = {}
    for name, circuit in (("encoder", enc), ("decoder", dec)):
        path = OUT / ("feedback_" + name + ".kmb")
        circuit.to_file(path, format="kmb")
        c = km.Circuit.from_file(path, format="kmb")
        assert c.num_qubits == 90 and c.num_bits == 0
        circuits[name] = c
        report[name] = dict(sha256=audit.sha256(path), qubits=c.num_qubits,
                            static=int(c.operation_statistics().num_toffoli_like))
    rng = random.Random(43304)
    rows = list(data["prefixes"])
    for _ in range(1024):
        a, r, t, u = (rng.randrange(1, 4096) for _ in range(4))
        ar1 = p.FIELD.mul(a, r)
        ar2 = p.FIELD.mul(ar1, r)
        rows.extend([(a, ar1, ar2, p.FIELD.mul(ar2, r)), (a, ar1, ar2, u),
                     (a, r, t, u), (0, a, t, u), (0, 0, a, u), (0, 0, 0, a)])
    fifth = [rng.randrange(4096) for _ in rows]
    states = [p.exp407.bm.bm_prefix_states(row, p.FIELD)[-1].key() for row in rows]
    packed = []
    counts = {}
    for row, state, s4 in zip(rows, states, fifth, strict=True):
        signature = str(state[2:4])
        counts[signature] = counts.get(signature, 0) + 1
        d = s4
        for c, symbol in zip(state[0], reversed(row)):
            d ^= p.FIELD.mul(c, symbol)
        w, aux = p.exp407.state_register(state)
        packed.append([*w, *aux, d])
    def bits(values):
        return ((np.asarray(values, dtype=np.uint16)[:, None] >> np.arange(12)) & 1).T
    raw = np.vstack([p.exp407.words_to_bits(np.asarray(rows, dtype=np.uint16)),
                     np.zeros((30, len(rows))), bits(fifth)]).astype(bool)
    packed = np.asarray(packed, dtype=np.uint16)
    target = np.vstack([p.exp407.words_to_bits(packed[:, :4]), packed[:, 4:34].T,
                        bits(packed[:, -1])]).astype(bool)
    for name, src, dst in (("encoder", raw, target), ("decoder", target, raw)):
        s = km.Simulator(batch_size=len(rows), seed=43304, debug_print=False, counting_operations=True)
        s.use_same_registers_as(circuits[name])
        wires = km.array([km.q(i) for i in range(90)])
        s.write_across_shots(wires, src)
        s.do(circuits[name])
        bad = np.flatnonzero((np.asarray(s.read_across_shots(wires)) != dst).any(0))
        phase = np.count_nonzero(s.read_phase_flipped_across_shots())
        if len(bad) or phase:
            raise ValueError((name, len(bad), bad[:10], phase))
        report[name].update(rows=len(rows), value_errors=0, phase_errors=0)
    report["signatures"] = counts
    print(report)
    (OUT / "feedback.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf8")


if __name__ == "__main__":
    main()
