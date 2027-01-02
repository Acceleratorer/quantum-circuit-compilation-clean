"""Exact ANF check of the small repeated-product windows in DQI V7.

The windows use only unconditional CX and CCX. This models each touched wire
as a Boolean polynomial over independent values at the window entry, with
Boolean idempotence x*x=x and XOR over GF(2). Equality of maps therefore checks
all computational-basis inputs and, for these real permutation gates, phase.
"""
from pathlib import Path
import json
import re
import sys

import numpy as np

from inspect_clusters import decode_window
from width import columns, PIN

OUT = Path(__file__).resolve().parent


def multiply(left, right):
    out = set()
    for a in left:
        for b in right:
            term = a | b
            if term in out:
                out.remove(term)
            else:
                out.add(term)
    return out


def wires(operands):
    return [int(x) for x in re.findall(r"q\[(\d+)\]", operands)]


def events(rows):
    out = []
    for pos, _, code, operands in rows:
        if code:
            out.append((pos, code, wires(operands)))
    return out


def apply(sequence, initial):
    state = {wire: poly.copy() for wire, poly in initial.items()}
    max_terms = 1
    for _, code, args in sequence:
        if len(set(args)) != len(args):
            raise ValueError(f"gate has aliased operands: opcode={code}, args={args}")
        if code == 33:
            x, y = args
            state[y].symmetric_difference_update(state[x])
            max_terms = max(max_terms, len(state[y]))
        elif code == 49:
            x, y, z = args
            state[z].symmetric_difference_update(multiply(state[x], state[y]))
            max_terms = max(max_terms, len(state[z]))
        else:
            raise ValueError(f"unexpected opcode {code}")
    return state, max_terms


def analyze(tables, loc, left, right, count):
    left, right, count = int(left), int(right), int(count)
    start_a = int(loc[left, 0])
    stop_a = int(loc[left + count - 1, 0]) + 1
    start_b = int(loc[right, 0])
    stop_b = int(loc[right + count - 1, 0]) + 1
    full = events(decode_window(tables, start_a, stop_b))
    a = [e for e in full if e[0] < stop_a]
    gap = [e for e in full if stop_a <= e[0] < start_b]
    b = [e for e in full if e[0] >= start_b]
    a_ccx = [args for _, code, args in a if code == 49]
    b_ccx = [args for _, code, args in b if code == 49]
    support = sorted({wire for _, _, args in full for wire in args})
    initial = {wire: {1 << i} for i, wire in enumerate(support)}
    identity = {wire: poly.copy() for wire, poly in initial.items()}

    a_map, a_terms = apply(a, initial)
    b_map, b_terms = apply(b, initial)
    full_map, full_terms = apply(full, initial)
    aa_map, aa_terms = apply(a + a, initial)
    ag_map, ag_terms = apply(a + gap, initial)
    ga_map, ga_terms = apply(gap + a, initial)

    def equal(x, y):
        return all(x[wire] == y[wire] for wire in support)

    return {
        "pair": [left, right, count],
        "instruction_range": [start_a, stop_b - 1],
        "support_wires": len(support),
        "gates": {"A": len(a), "gap": len(gap), "B": len(b), "full": len(full)},
        "paired_ccx_tuples_identical": a_ccx == b_ccx,
        "max_anf_terms": max(a_terms, b_terms, full_terms, aa_terms, ag_terms, ga_terms),
        "A_equals_B": equal(a_map, b_map),
        "A_is_involution": equal(aa_map, identity),
        "A_commutes_with_gap": equal(ag_map, ga_map),
        "full_window_is_identity": equal(full_map, identity),
    }


def main(kmb):
    tables = list(columns(Path(kmb)))
    saved = np.load(OUT / "locations.npz")
    loc, clusters = saved["loc"], saved["clusters"]
    results = []
    for cluster in clusters:
        result = analyze(tables, loc, *cluster)
        results.append(result)
        print({k: v for k, v in result.items() if k != "instruction_range"}, flush=True)
    (OUT / "exact.json").write_text(json.dumps({"parent": PIN, "clusters": results}, indent=2) + "\n")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("usage: python exact_boolean.py PATH_TO_dqi.kmb")
    main(sys.argv[1])
