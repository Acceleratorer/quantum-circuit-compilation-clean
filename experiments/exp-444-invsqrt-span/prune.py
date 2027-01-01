"""Cross-check the cost of pruning the never-written b632 condition."""
from screen import OUT, SOURCE, PIN, hashlib, json, km, np


def prune(lines, keep_measurements=False):
    out = []
    depth = 0
    dropped = []
    for i, line in enumerate(lines):
        op, *w = line.split()
        if "b632" in w and w[-2:] != ["if", "b632"]:
            raise ValueError("b632 can be written")
        if depth or "b632" in w:
            depth += (op == "PUSH_CONDITION") - (op == "POP_CONDITION")
            if keep_measurements and op in ("HMR", "PUSH_CONDITION", "POP_CONDITION"):
                out.append(line)
            if op in ("CCX", "CSWAP", "CCZ"):
                dropped.append([i, line])
        else:
            out.append(line)
    if depth:
        raise ValueError(depth)
    return km.Circuit("\n".join(out)), dropped


def run(circuit, xs):
    sim = km.Simulator(batch_size=len(xs), seed=444, debug_print=False, counting_operations=True)
    sim.use_same_registers_as(circuit)
    w = km.array([km.q(i) for i in range(36)])
    raw = ((xs[None, :] >> np.arange(36)[:, None]) & 1).astype(bool)
    sim.write_across_shots(w, raw)
    sim.do(circuit)
    if not np.array_equal(raw, sim.read_across_shots(w)):
        raise ValueError("dirty register")
    stats = sim.operation_statistics()
    costs = dict(toffolis=int(stats.num_toffoli_like), t=int(stats.num_t_like),
                 rotations=int(stats.num_z_pow(min_clifford_hierarchy_level=4)))
    return costs, [sim.read_shot_phase(i) for i in range(len(xs))]


if __name__ == "__main__":
    assert hashlib.sha256(SOURCE.read_bytes()).hexdigest() == PIN
    c = km.Circuit.from_file(SOURCE, format="kmb")
    pruned, dropped = prune(str(c).splitlines())
    saved = json.loads((OUT / "result.json").read_text())
    assert all(p["inactive"] == dropped for p in saved["panels"])
    xs = np.concatenate([np.arange(1, 4097), np.random.default_rng(444).integers(1, 3133452, 4096)])
    cost, phases = run(c, xs)
    other, check = run(pruned, xs)
    aligned, _ = prune(str(c).splitlines(), keep_measurements=True)
    aligned_cost, aligned_phases = run(aligned, xs)
    if cost != aligned_cost or phases != check or phases != aligned_phases:
        raise ValueError((cost, other, sum(a != b for a,b in zip(phases, check))))
    report = dict(shots=len(xs), before=int(c.operation_statistics().num_toffoli_like),
                  after=int(pruned.operation_statistics().num_toffoli_like),
                  original=cost, pruned=other, retaining_hmr=aligned_cost, value_errors=0, phase_differences=0)
    print(report)
    (OUT / "prune.json").write_text(json.dumps(report, indent=2) + "\n")
