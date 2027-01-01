# Compose four pinned decoder tails with in-place scratch parking.
import json
import sys
from pathlib import Path

import numpy as np

OUT = Path(__file__).resolve().parent
sys.path.insert(0, str(OUT.parent / "exp-429-shared-output-tag-minimum"))
import collision_audit as audit

p = audit.load_module("p2", OUT.parent / "exp-427-p2-quotient-cleanup/p2_quotient_cleanup.py")
sim = audit.load_module("cross", OUT.parent / "exp-428-p2-cross-output-audit/cross_output_audit.py")
km = p.km
# Branch, input (L, shift), parked shift. L=4 has already been consumed
# when the first wrapper borrows q74, so the high L bit is clean.
STAGES = [
    ("p3_p4", {(4, 1), (0, 5)}, 5),
    ("p0", {(1, 4)}, 3),
    ("p1", {(3, 1)}, 1),
    ("p2", {(2, 2)}, 0),
]


def compact_pair(hashes):
    pair = km.Circuit()
    for name, digest in (
        ("p3", "9605e3b2f82cc137e1998bba98cd645da3ab80ec21ce48af95c52e8c20ee62f4"),
        ("p4", "a375377b88e25480b6726a6ab687eb01d02e6510f41849f49fe7a472835d40f2"),
    ):
        path = OUT.parent / "exp-415-selective-bm-decoder" / f"{name}_stage_adapter_selective_decoder.kmb"
        if audit.sha256(path) != digest:
            raise ValueError(name)
        hashes[name] = digest
        pair += km.Circuit.from_file(path, format="kmb")
    # Exp-418 clears q74 iff low L bits are zero and word 3 is nonzero.
    # Two passes cancel the initial dirty values. Only the first pass
    # injects c0*c1, which propagates to q74 through the other controls.
    b = km.CircuitBuilder()
    q = list(b.alloc_qubits(78))
    controls = [q[72], q[73], *q[36:48]]
    for wire in controls:
        b.x(wire)
    b.ccx(q[72], q[73], q[74])
    ladder = [(q[48+i], controls[2+i], q[49+i]) for i in range(11)]
    # Toggle q74 at the top of the ladder, then
    # uncompute. Repeat without the injection to cancel dirty terms.
    for inject in (True, False):
        if inject:
            b.ccx(controls[0], controls[1], q[48])
        for gate in ladder:
            b.ccx(*gate)
        b.ccx(q[59], controls[-1], q[74])
        for gate in reversed(ladder):
            b.ccx(*gate)
        if inject:
            b.ccx(controls[0], controls[1], q[48])
    for wire in controls:
        b.x(wire)
    return pair + b.finish_circuit()


def wrapper(scratch, shift):
    b = km.CircuitBuilder()
    q = list(b.alloc_qubits(78))
    flag = q[74]
    # After each decoder, new outputs have L=shift=0. Older outputs
    # have L=0 and odd shift. The two residual classes have L=2 or 3.
    controls = [(q[72], 0), (q[73], 0), (q[75], int(shift == 0))]

    def toggle():
        p.exp415.mcx_pattern(b, controls, flag, p.dirty_wires(q, controls, flag))

    toggle()
    for j, i in enumerate(scratch):
        b.cswap(flag, q[i], q[48 + j])
    if shift:
        # Change the high bits first, then clear flag using the new
        # unique signature. Include all bits to exclude earlier outputs.
        for bit in (2, 1, 0):
            if shift >> bit & 1:
                b.cx(flag, q[75 + bit])
        controls = controls[:2] + [(q[75+i], shift >> i & 1) for i in range(3)]
    toggle()
    return b.finish_circuit()


def main():
    d = p.prepare_corpus()
    words, added = d["input_words"], d["input_added"]
    expected, flags = words.copy(), added.copy()
    scratch = sorted(d["global_zero"])
    combined, counts, hashes = km.Circuit(), {}, {}
    for name, signatures, shift in STAGES:
        path, digest = audit.KMB_SOURCES[name]
        if audit.sha256(path) != digest:
            raise ValueError(name)
        hashes[name] = digest
        c = km.Circuit.from_file(path, format="kmb")
        rows = np.array([(s[2], s[3]) in signatures for s in d["states"]])
        counts[name] = int(rows.sum())
        out, aux, phase, _ = sim.simulate(km, p.exp407, c, words, added, 430)
        assert not aux[rows].any() and not phase.any()
        oracle = d["expected_words"] if name == "p2" else np.asarray(d["prefixes"])
        assert np.array_equal(out[rows], oracle[rows])
        expected[rows] = oracle[rows]
        if name == "p3_p4":
            c = compact_pair(hashes)
        flags[rows] = 0
        flags[rows, 27:] = [(shift >> i) & 1 for i in range(3)]
        combined += c + wrapper(scratch, shift)
    artifact = OUT / "parked.kmb"
    combined.to_file(artifact, format="kmb")
    combined = km.Circuit.from_file(artifact, format="kmb")
    report = dict(sha256=audit.sha256(artifact), targets=counts, sources=hashes, scratch=scratch,
                  qubits=combined.num_qubits, static=int(combined.operation_statistics().num_toffoli_like),
                  rows=len(words), panels=[])
    for seed in (430, 20270101, 263):
        w, a, phase, paid = sim.simulate(km, p.exp407, combined, words, added, seed)
        bad = np.flatnonzero((w != expected).any(1) | (a != flags).any(1))
        report["panels"].append(dict(seed=seed, value_errors=len(bad), phase_errors=int(phase.sum()),
                                     mean_toffolis=paid/len(words)))
        if len(bad) or phase.any():
            print(bad[:8], np.flatnonzero(phase)[:8], a[bad[:3], 24:], flags[bad[:3], 24:])
            raise ValueError(report)
    print(report)
    (OUT / "result.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
