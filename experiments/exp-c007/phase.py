"""Find CCZ gates whose cubic sign is a sum of quadratic signs on wires that are live together at some time.

CZ and Z are free and commute with every value gate, so the sign (-1)^(abc) can be paid anywhere after its condition
bits are known. The free signs are the products of two wires at one time. A value gate that adds p to a wire makes
the products p*y with every live wire y it does not write available (p times a written wire is cubic), so the span grows with each CCX or CSWAP in the window.

    python phase.py CIRCUIT.kmx [--samples N] [--traces N] [--reach K]
"""
import argparse
import random
import time

from reuse import Span, inputs, parse, run, slices, step


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("circuit")
    ap.add_argument("--samples", type=int, default=32768)
    ap.add_argument("--traces", type=int, default=3)
    ap.add_argument("--reach", type=int, default=120, help="value gates on each side of the CCZ")
    a = ap.parse_args()
    rows = parse(a.circuit)
    width = 1 + max(int(t[1:]) for _, _, args, _ in rows for t in args if t[0] == "q" and t[1:].isdigit())
    xs = inputs(a.samples)
    ones = (1 << len(xs)) - 1
    for seed in range(a.traces):
        rng = random.Random(seed)
        outcome = (lambda line: seed) if seed in (0, 1) else (lambda line: rng.getrandbits(1))
        q = slices(xs, width)
        trace = run(rows, list(q), ones, outcome)
        sites = [j for j, t in enumerate(trace) if t[1] == "CCZ"]
        gates = [j for j, t in enumerate(trace) if t[1] in ("CCX", "CSWAP")]
        # Live wires just before every value gate and every CCZ that some window needs.
        live, need = {}, set(sites) | set(gates)
        for j, (line, op, w, undo, p, conds) in enumerate(trace):
            if j in need:
                live[j] = list(q)
            step(q, op, w, undo, p, ones)
        for j in sites:
            t0 = time.time()
            line, _, w, _, f, conds = trace[j]
            known = max(conds, default=-1)
            span, hit = Span(f), "zero" if not f else None
            base = live[j]
            for x in range(width):
                span.add(base[x])
                for y in range(x):
                    span.add(base[x] & base[y])
            span.add(ones)
            hit = hit or (None if span.rest else "live pairs")
            near = [k for k in reversed([g for g in gates if known < g < j][-a.reach:])], [g for g in gates if g > j][: a.reach]
            for side, ks in zip(("back", "forward"), near):
                for n, k in enumerate(ks, 1):
                    if hit:
                        break
                    p = trace[k][4]
                    written = set(trace[k][2][-2:] if trace[k][1] == "CSWAP" else trace[k][2][-1:])
                    if p and (span.add(p) or any([span.add(p & v) for i, v in enumerate(live[k]) if i not in written])):
                        hit = f"{side} to line {trace[k][0]} ({n} value gates)"
            print(f"trace {seed} line {line}: sign on {f.bit_count() / len(xs):.4f} of inputs, known since op {known}, "
                  f"{len(near[0])}+{len(near[1])} gates, dims {span.n}, {hit or 'needed'}, {time.time() - t0:.0f} s", flush=True)


if __name__ == "__main__":
    main()
