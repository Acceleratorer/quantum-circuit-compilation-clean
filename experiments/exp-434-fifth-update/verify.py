"""Compare both bank directions to direct BM states for five symbols."""
import itertools
import json

import numpy as np

from update import OUT, audit, build, km, p, update


def panels(sixth):
    root = next(i for i in range(4096) if p.FIELD.mul(i, i) ^ i ^ 1 == 0)
    yield "embedded_gf4", list(itertools.product((0, 1, root, root ^ 1), repeat=6 if sixth else 5))
    rng = np.random.default_rng(434)
    cases = []
    for _ in range(256):
        a, r, t, u = map(int, rng.integers(1, 4096, 4))
        x = p.FIELD.mul(a, r)
        y = p.FIELD.mul(x, r)
        for row in [(a, x, y, p.FIELD.mul(y, r)), (a, x, y, u), (a, r, t, u),
                    (0, a, t, u), (0, 0, a, u), (0, 0, 0, a), (0, 0, 0, 0)]:
            state = p.exp407.bm.bm_prefix_states(row, p.FIELD)[-1].key()
            feedback = 0
            for c, s in zip(state[0], reversed(row)):
                feedback ^= p.FIELD.mul(c, s)
            cases.extend([(*row, feedback), (*row, feedback ^ a)])
    if sixth:
        extended = []
        for row in cases:
            state = p.exp407.bm.bm_prefix_states(row, p.FIELD)[-1].key()
            feedback = 0
            for c, s in zip(state[0], reversed(row)):
                feedback ^= p.FIELD.mul(c, s)
            extended.extend([(*row, feedback), (*row, feedback ^ int(rng.integers(1, 4096)))])
        cases = extended
    yield "forced_discrepancies", cases
    yield "uniform", [tuple(map(int, row)) for row in rng.integers(0, 4096, (4096, 6 if sixth else 5))]


def reference(rows, fused, sixth):
    rng = np.random.default_rng(43470)
    words = rng.integers(0, 4096, (len(rows), 70), dtype=np.uint16)
    words[:, :len(rows[0])] = rows
    def bits(values, n=12):
        return ((np.asarray(values)[:, None] >> np.arange(n)) & 1).ravel()
    raw = np.zeros((898, len(rows)), dtype=bool)
    raw[:840] = bits(words.ravel()).reshape(len(rows), 840).T
    expected = raw.copy()
    counts = {}
    for i, row in enumerate(rows):
        states = p.exp407.bm.bm_prefix_states(row, p.FIELD)
        c, backup, length, shift, last = states[-1].key()
        if len(c) > 6 or len(backup) > 2:
            raise ValueError((c, backup))
        width = len(row)
        expected[:12*width, i] = bits(list(c) + [0] * (width - len(c)))
        b1, b2 = list(backup) + [0] * (2 - len(backup))
        expected[840:864, i] = bits([b1, last])
        expected[864:870, i] = bits([length, shift], 3)
        expected[870:882, i] = bits([b2])
        if fused and not sixth:
            discrepancy = int(words[i, 5])
            for coefficient, symbol in zip(c, reversed(row)):
                discrepancy ^= p.FIELD.mul(coefficient, symbol)
            expected[60:72, i] = bits([discrepancy])
        pair = f"{states[-2].key()[2:4]} -> {(length, shift)}"
        counts[pair] = counts.get(pair, 0) + 1
    return raw, expected, counts


def main(fused, sixth=False):
    circuit, stage = build(fused)
    tag = "sixth_" if fused else ""
    if sixth:
        stage = update(sixth=True)
        circuit = circuit + stage
        tag = "state6_"
    if any(line.split()[0] not in {"X", "CX", "CCX", "CSWAP", "SWAP"} for line in str(circuit).splitlines()):
        raise ValueError("not a permutation circuit")
    reverse = km.Circuit("\n".join(reversed(str(circuit).splitlines())))
    report = dict(update_static=int(stage.operation_statistics().num_toffoli_like), panels={})
    circuits = {}
    for name, c in (("forward", circuit), ("reverse", reverse)):
        path = OUT / (tag + name + ".kmb")
        c.to_file(path, format="kmb")
        c = km.Circuit.from_file(path, format="kmb")
        assert c.num_qubits == 898 and c.num_bits == 0
        circuits[name] = c
        report[name] = dict(sha256=audit.sha256(path), qubits=c.num_qubits,
                            static=int(c.operation_statistics().num_toffoli_like))
    print(report, flush=True)
    for panel, rows in panels(sixth):
        raw, expected, counts = reference(rows, fused, sixth)
        stats = dict(rows=len(rows), transitions=counts)
        for name, src, dst in (("forward", raw, expected), ("reverse", expected, raw)):
            sim = km.Simulator(batch_size=len(rows), seed=434, debug_print=False, counting_operations=True)
            sim.use_same_registers_as(circuits[name])
            wires = km.array([km.q(i) for i in range(898)])
            sim.write_across_shots(wires, src)
            sim.do(circuits[name])
            diff = np.asarray(sim.read_across_shots(wires)) != dst
            bad = np.flatnonzero(diff.any(0))
            phase = int(np.count_nonzero(sim.read_phase_flipped_across_shots()))
            if len(bad) or phase:
                raise ValueError((panel, name, len(bad), phase,
                                  [(rows[i], np.flatnonzero(diff[:, i])) for i in bad[:4]]))
            stats[name] = dict(value_errors=0, phase_errors=0,
                               mean_toffolis=sim.operation_statistics().num_toffoli_like / len(rows))
        report["panels"][panel] = stats
        print(panel, len(rows), len(counts), flush=True)
    (OUT / (tag + "result.json")).write_text(json.dumps(report, indent=2) + "\n", encoding="utf8")


if __name__ == "__main__":
    main(False)
    main(True)
    main(True, True)
