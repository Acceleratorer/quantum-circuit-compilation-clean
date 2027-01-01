"""Stream the connected circuit through one register bank in each direction."""
import hashlib
import tempfile
from jacobi import OUT, extract, fold, km, np, panel, targets, words_to_bits, json


def stages():
    for off in range(0, 70, 2):
        for i, circuit in enumerate(extract(off)):
            yield "reciprocal" if i else "normalize", circuit
    for circuit in fold():
        yield "fold", circuit


def run(rows, folder):
    src = np.zeros((len(rows), 72), dtype=np.uint16)
    src[:, :70] = rows
    raw = words_to_bits(src)
    expected = words_to_bits(targets(rows))
    wires = km.array([km.q(i) for i in range(864)])

    def start(data):
        s = km.Simulator(batch_size=len(rows), seed=443, debug_print=False, counting_operations=True)
        s.use_same_registers_as(km.Circuit("CX q0 q863"))
        s.write_across_shots(wires, data)
        return s

    def verify(s, dst):
        bits = np.asarray(s.read_across_shots(wires))
        if np.any(bits != dst) or np.any(s.read_phase_flipped_across_shots()):
            raise ValueError(("value or phase", np.argwhere(bits != dst)[:5]))
        if s.operation_statistics().num_toffoli_like != len(rows)*sum(costs.values()):
            raise ValueError("count")

    costs = dict(normalize=0, reciprocal=0, fold=0)
    digest = hashlib.sha256()
    s = start(raw)
    paths = []
    for i, (name, c) in enumerate(stages()):
        if c.num_qubits > 864 or c.num_bits:
            raise ValueError("layout")
        path = folder / f"{i}.kmb"
        c.to_file(path, format="kmb")
        paths.append(path)
        digest.update(hashlib.sha256(path.read_bytes()).digest())
        circuit = km.Circuit.from_file(path, format="kmb")
        costs[name] += int(circuit.operation_statistics().num_toffoli_like)
        s.do(circuit)
        if i % 20 == 0:
            print(i, costs, flush=True)
    verify(s, expected)
    print("forward passed", costs, flush=True)
    s = start(expected)
    for path in reversed(paths):
        c = km.Circuit.from_file(path, format="kmb")
        s.do(km.Circuit("\n".join(reversed(str(c).splitlines()))))
    verify(s, raw)
    return dict(rows_each_way=len(rows), width=864, costs=costs, total_each_way=sum(costs.values()),
                stages=len(paths), kmb_digest_chain=digest.hexdigest(), value_errors=0, phase_errors=0)


if __name__ == "__main__":
    from pathlib import Path
    rows, excluded = panel()
    with tempfile.TemporaryDirectory(dir=OUT) as tmp:
        result = run(rows, Path(tmp))
    result["excluded"] = len(excluded)
    print(result)
    (OUT / "native.json").write_text(json.dumps(result, indent=2) + "\n")
