"""Schedule each low product independently across high-product boundaries."""
from functools import partial
from importlib import import_module
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
base = import_module("experiments.exp-f227.build")
from stream_high import solve, HIGH


def segments(ops, bit):
    projected = [
        ("out", op[1], op[2], [v & bit for v in op[3]]) if op[0] == "out" else op
        for op in ops
    ]
    cuts = [0] + [i+1 for i, op in enumerate(ops) if op[0] != "cx"]
    if cuts[-1] != len(ops):
        cuts.append(len(ops))
    start = 0
    while start < len(cuts)-1:
        lo, hi = start, len(cuts)
        while hi - lo > 1:
            mid = (lo + hi) // 2
            mask = solve(projected[cuts[start]:cuts[mid]])
            if mask is None:
                hi = mid
            else:
                lo, best = mid, mask
        assert lo > start
        yield cuts[start], best
        start = lo


def partition(ops):
    changes = {}
    for bit in (1, 2, 4):
        for at, mask in segments(ops, bit << 128):
            changes.setdefault(at, []).append((bit, mask))
    current = dict.fromkeys(HIGH, 0)
    cuts = sorted(changes) + [len(ops)]
    for a, b in zip(cuts, cuts[1:]):
        for bit, mask in changes[a]:
            for i in HIGH:
                current[i] = (current[i] & ~bit) | mask[i]
        yield ops[a:b], current.copy()
        for op, ids, *_ in ops[a:b]:
            if op == "cx":
                current[ids[1]] ^= current[ids[0]]
            elif op == "reset":
                current[ids[0]] = 0


if __name__ == "__main__":
    base.stream.main(HERE / "out/independent", partial(base.compile_all, planner=partition), encode_first=True)
