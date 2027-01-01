"""Measure a paired feedback window. The host supplies the C coefficients."""
import json
import numpy as np
from shared import OUT, ar, audit, bm, discrepancy, fixtures, km, p


def window(k, offset, size):
    b = km.CircuitBuilder()
    raw = [b.alloc_qubits(12) for _ in range(70)]
    coeff = [b.alloc_qubits(12) for _ in range(4)]
    square = ar.square_columns(12)
    root = ar.inverse_columns(square)
    for j, x in enumerate(coeff[:size], offset + 1):
        ar.linear_inplace(b, x, square)
        for lane in (0, 1):
            ar.mul_xor(b, x, raw[2*(k-j)+lane], raw[2*k+lane])
        ar.linear_inplace(b, x, root)
    return b.finish_circuit()


def words_to_bits(words):
    return ((words[:, :, None] >> np.arange(12)) & 1).reshape(len(words), -1).T.astype(bool)


def main():
    samples = [(row, bm.bm_prefix_states(row, p.FIELD)) for _, _, row in fixtures()]
    report = dict(host_supplied_coefficients=True, rows=len(samples), pairs=0,
                  skipped=0, window_rows=0, static_all_balanced=0, steps=[])
    for k in range(1, 35):
        i = 2*k
        keep = [(row, st) for row, st in samples if st[i].linear_complexity <= k]
        report["skipped"] += len(samples)-len(keep)
        report["pairs"] += len(keep)
        raw = np.asarray([row for row, _ in keep], dtype=np.uint16)
        coeff = np.zeros((len(keep), k), dtype=np.uint16)
        expected = raw.copy()
        for idx, (row, st) in enumerate(keep):
            c = st[i].c_coefficients
            coeff[idx, :len(c)] = c
            for t in (i, i+1):
                expected[idx, t] = discrepancy(row, t, st[t].c_coefficients, p.FIELD)
        gates = 0
        for offset in range(0, k, 4):
            size = min(4, k-offset)
            c = window(k, offset, size)
            if c.num_qubits != 889:
                raise ValueError(c.num_qubits)
            if k == 34 and offset == 0:
                path = OUT / "final_pair_first_window.kmb"
                c.to_file(path, format="kmb")
                c = km.Circuit.from_file(path, format="kmb")
                report["example_sha256"] = audit.sha256(path)
            batch = len(keep)
            inp = np.zeros((batch, 74), dtype=np.uint16)
            inp[:, :70] = raw
            inp[:, 70:70+size] = coeff[:, offset:offset+size]
            sim = km.Simulator(batch_size=batch, seed=436+k+offset,
                               debug_print=False, counting_operations=True)
            sim.use_same_registers_as(c)
            wires = km.array([km.q(j) for j in range(889)])
            sim.write_across_shots(wires[:888], words_to_bits(inp))
            sim.do(c)
            paid = int(c.operation_statistics().num_toffoli_like)
            if sim.operation_statistics().num_toffoli_like != batch*paid:
                raise ValueError("inconsistent gate count")
            gates += paid
            bits = np.asarray(sim.read_across_shots(wires), dtype=np.uint16)
            out = (bits[:888].T.reshape(batch, 74, 12) @ (1 << np.arange(12))).astype(np.uint16)
            out[:, i:i+2], raw[:, i:i+2] = inp[:, i:i+2], out[:, i:i+2].copy()
            if not np.array_equal(inp, out) or bits[888].any() or np.any(sim.read_phase_flipped_across_shots()):
                raise ValueError(("workspace or phase", k, offset))
            report["window_rows"] += batch
        if not np.array_equal(raw, expected):
            raise ValueError(("pair", k, np.flatnonzero((raw != expected).any(1))[:5]))
        report["static_all_balanced"] += gates
        report["steps"].append(dict(k=k, pairs=len(keep), windows=(k+3)//4, static=gates))
    report.update(width=889, value_errors=0, phase_errors=0)
    print({k:v for k,v in report.items() if k != "steps"})
    (OUT / "window.json").write_text(json.dumps(report, indent=2) + "\n")


if __name__ == "__main__":
    main()
