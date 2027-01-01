"""Check short blocks, untouched suffixes and reciprocal stride boundaries."""
import json
import numpy as np

from block import OUT, build, cancelled, field, km, reference, samples


def check(m):
    rows = list(samples(m, 48)) + list(cancelled(m, 16))
    raw, expected, degrees = reference(rows, m)
    if str(m-1) not in degrees and not any(int(k) < m for k in degrees):
        raise ValueError("missing cancellation")
    c = build(m)
    rev = km.Circuit("\n".join(reversed(str(c).splitlines())))
    wires = km.array([km.q(i) for i in range(876)])
    for src, dst, circ in ((raw, expected, c), (expected, raw, rev)):
        sim = km.Simulator(batch_size=len(rows), seed=442, debug_print=False, counting_operations=True)
        sim.use_same_registers_as(circ)
        sim.write_across_shots(wires, src)
        sim.do(circ)
        if not np.array_equal(sim.read_across_shots(wires), dst) or np.any(sim.read_phase_flipped_across_shots()):
            raise ValueError((m, "state or phase"))
    return dict(m=m, cases=len(rows), degrees=degrees,
                gates=int(c.operation_statistics().num_toffoli_like))


if __name__ == "__main__":
    results = []
    for m in (2, 3, 4, 5, 8, 15, 16, 17, 24, 32):
        results.append(check(m))
        print(results[-1], flush=True)
    (OUT / "boundary.json").write_text(json.dumps(results, indent=2) + "\n")
