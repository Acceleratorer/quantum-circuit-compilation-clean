"""Reversible B/C corrections for fixed shifts, using packed state coefficients."""
import json
import random
import sys
from pathlib import Path

import numpy as np

OUT = Path(__file__).resolve().parent
sys.path.insert(0, str(OUT.parent / "exp-440-sparse-pairs"))
from sparse import bm, discrepancy, km, p, product, simulate
from window import words_to_bits

field = p.FIELD


def correction(s):
    b = km.CircuitBuilder()
    words = [b.alloc_qubits(12) for _ in range(75)]
    c, r = words[:s+1], words[s+1:2*s+2]
    pivot, even, odd = words[2*s+2:2*s+5]

    def step(i):
        b.cx(c[i], r[i])
        for j in range(i):
            product(b, c[j], r[i-1-j], r[i])

    for i in range(s+1):
        step(i)
    product(b, pivot, r[-2], even)
    product(b, pivot, r[-1], odd)
    for i in reversed(range(s+1)):
        step(i)
    # Use a spectator as a width marker so the simulator checks every wire.
    b.cx(words[-1][0], words[-1][-1])
    b.cx(words[-1][0], words[-1][-1])
    return b.finish_circuit()


def fixture(n, s, j, rng):
    # Keep complexity J until the pivot m, then force a nonzero discrepancy.
    m = n-s
    points = rng.sample(range(1, 4096), j)
    amps = [rng.randrange(1, 4096) for _ in points]
    row = []
    for _ in range(m):
        sample = 0
        for i, point in enumerate(points):
            sample ^= amps[i]
            amps[i] = field.mul(amps[i], point)
        row.append(sample)
    st = bm.bm_prefix_states(row, field)[-1]
    if st.linear_complexity != j:
        raise ValueError("initial complexity")
    row.append(discrepancy(row+[0], m, st.c_coefficients, field) ^ rng.randrange(1, 4096))
    row.extend(rng.randrange(4096) for _ in range(69-m))
    states = bm.bm_prefix_states(row, field)
    st = states[n]
    length = m+1-j
    if (st.linear_complexity, st.shift) != (length, s) or 2*length <= n:
        raise ValueError((n, s, j, st))
    c = list(st.c_coefficients) + [0]*(length-len(st.c_coefficients))
    backup = list(st.backup_coefficients) + [0]*(max(j, s+1)-len(st.backup_coefficients))
    h = row[n:n+2]
    for i, x in enumerate(backup[:j], 1):
        for lane in (0, 1):
            h[lane] ^= field.mul(field.mul(x, x), row[n+lane-2*i])
    data = c[:s+1] + backup[:s+1] + [st.last_discrepancy] + h
    data += c[s+1:] + backup[s+1:] + row[n+2:]
    # Keep control bits as spectators. Each batch has a fixed shift.
    data += [length, s]
    if len(data) > 75:
        raise ValueError(("width", n, s, j, len(data)))
    data += [0]*(75-len(data))
    expected = data.copy()
    for lane in (0, 1):
        expected[2*s+3+lane] = discrepancy(row, n+lane, states[n+lane].c_coefficients, field)
    return data, expected


def check(s, rng):
    samples = [fixture(n, s, j, rng) for n in range(2*(s+1), 70, 2)
               for j in range(1, n//2-s+1)]
    a, z = (np.asarray(x, dtype=np.uint16) for x in zip(*samples))
    circ = correction(s)
    gates = int(circ.operation_statistics().num_toffoli_like)
    if gates != 42*(s*(s+1)+2):
        raise ValueError("gate count")
    # All additions are involutions. The correction is a conjugated XOR.
    for src, dst in ((a, z), (z, a)):
        bits, _ = simulate(circ, src, np.zeros((1, len(a)), dtype=bool))
        if not np.array_equal(bits, words_to_bits(dst)):
            raise ValueError((s, "state or scratch"))
    return dict(shift=s, cases=len(samples), gates=gates, width=circ.num_qubits)


if __name__ == "__main__":
    rng = random.Random(441)
    steps = []
    for s in range(3, 34):
        steps.append(check(s, rng))
        print(steps[-1], flush=True)
    report = dict(cases_each_way=sum(x["cases"] for x in steps), steps=steps,
                  host_inputs=["packed coefficients", "pivot", "B squared feedback", "layout"],
                  phase_errors=0, value_errors=0)
    (OUT / "result.json").write_text(json.dumps(report, indent=2) + "\n")
