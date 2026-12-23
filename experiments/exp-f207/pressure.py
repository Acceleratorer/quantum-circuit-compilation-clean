"""Measure the actual high rank and the fixed-order future demand."""

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from stream_high import HERE, c, events, partition


def measure(rows):
    gates, _, windows, snaps = c.schedule(rows)
    val = c.high_truth(gates)
    rank = lambda values: len(c.base.factor(values))
    ranks = [rank([val(q[i]) for i in c.HIGH]) for q in snaps.values()]
    future = []
    need = [val(1 << i) for i in range(3, 11)]
    demand = []
    for j in range(len(gates) - 1, 0, -1):
        _, a, b, t = gates[j]
        if t >= 47:
            future.append(val(1 << (47 + j)))
            demand.append(rank(need + future) - rank(future))
        need.extend([val(x & c.HIGH_MASK) for x in (a, b)])
    chunks = partition(events(rows, gates, windows, snaps))
    return {
        "snapshots": len(ranks),
        "min_rank": min(ranks),
        "max_rank": max(ranks),
        "peak_prior_demand": max(demand),
        "middle_groups": [sum(row[0] == "out" for row in ops) for ops, _ in chunks],
    }


if __name__ == "__main__":
    results = {
        k: measure(rows) for k, rows in enumerate(c.p.m.load()) if k in (1, 5, 7, 11)
    }
    (HERE / "pressure.json").write_text(json.dumps(results, indent=2) + "\n")
    print(results)
