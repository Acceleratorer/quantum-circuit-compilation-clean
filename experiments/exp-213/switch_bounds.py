"""Compute necessary switch counts from the control patterns of the public notebook."""

import ast
import itertools
import json
from pathlib import Path
import sys

import numpy as np
from scipy.optimize import LinearConstraint, milp


def routing_data(path):
    notebook = json.loads(Path(path).read_text(encoding="utf8"))
    for cell in notebook["cells"]:
        for line in "".join(cell["source"]).splitlines():
            if line.startswith("patterns,gates,wires="):
                patterns, gates, wires = ast.literal_eval(line.split("=", 1)[1])
                assert wires == list(range(20)) and len(patterns) == 11
                assert sum(op == 50 for op, *_ in gates) == 28
                return patterns, gates
    raise ValueError("Missing routing data. Check the source version.")


def rank(rows):
    pivots = {}
    for x in rows:
        while x:
            bit = x.bit_length()
            if bit not in pivots:
                pivots[bit] = x
                break
            x ^= pivots[bit]
    return len(pivots)


def transform(pattern, gates):
    data = [1 << j for j in range(20)] + [0] * 16
    for op, a, b, c in gates:
        if op == 33:
            data[b] ^= data[a]
        elif op == 50:
            if pattern & 1:
                data[b], data[c] = data[c], data[b]
            pattern >>= 1
        else:
            raise ValueError(op)
    assert not any(data[20:])
    return data[:20]


def bounds(patterns, gates, mask):
    cuts = {0}
    for bit in range(28):
        cut = sum(((x >> bit) & 1) << j for j, x in enumerate(patterns))
        cuts.update({c ^ cut for c in cuts})
    cuts = np.array(sorted(cuts - {0}))
    maps = [transform(p & mask, gates) for p in patterns]
    rows, lower = [], []
    for size in range(2, len(maps) + 1):
        for subset in itertools.combinations(range(len(maps)), size):
            selected = sum(1 << j for j in subset)
            rows.append(((cuts & selected) != 0) & ((cuts & selected) != selected))
            anchor = maps[subset[0]]
            lower.append(rank(a ^ b for j in subset[1:] for a, b in zip(anchor, maps[j])))
    result = dict(original=mask.bit_count(), cuts=len(cuts), constraints=len(rows))
    for key, n in [("pairs", 55), ("all_subsets", len(rows))]:
        matrix = np.asarray(rows[:n], dtype=float)
        fit = milp(np.ones(len(cuts)), integrality=1,
                   constraints=LinearConstraint(matrix, lower[:n], np.inf))
        assert fit.success and abs(fit.fun - fit.mip_dual_bound) < 1e-6
        assert np.all(matrix @ np.rint(fit.x) >= lower[:n])
        result[key] = round(fit.fun)
    return result


if __name__ == "__main__":
    data = routing_data(sys.argv[1])
    print(json.dumps([bounds(*data, mask) for mask in (0xfffff00, 0xfffffff)], indent=2))
