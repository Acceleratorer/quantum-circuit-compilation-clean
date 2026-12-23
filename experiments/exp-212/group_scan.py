"""Search for lower product counts in the chemistry loaders of exp-208."""

from collections import defaultdict
from functools import lru_cache, reduce
from itertools import combinations
import io
import json
import operator
from pathlib import Path
import sys
import zipfile

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "exp-211"))
from loader_scan import trace_loader, unused_angles


def insert(pivots, value):
    while value:
        bit = value.bit_length()
        if bit not in pivots:
            pivots[bit] = value
            return
        value ^= pivots[bit]


def groups(masks):
    positions = {v: i for i, v in enumerate(masks)}
    assert len(positions) == len(masks) and 0 not in positions
    pairs = defaultdict(list)
    for i, j in combinations(range(len(masks)), 2):
        v = masks[i] ^ masks[j]
        k = positions.get(v, -1)
        if k > j:
            yield (i, j, k)
        for a, b in pairs[v]:
            if b < i:
                yield (a, b, i, j)
        pairs[v].append((i, j))


def scan(src, slot, words, unused, *, first_step=None, all_rows=False):
    gates, trials, full, target, care = trace_loader(src, slot, words, unused)
    n = len(words)
    common = full if all_rows else reduce(operator.and_, care)
    # Retain only rows on which all five output words matter.
    initial = [(x >> n) | ((x & ((1 << n) - 1)) << n) for x in target[:46]]
    controls = []
    for _, pos, state in trials:
        _, _, a, b = gates[pos]
        controls.append((state[a], state[b]))
    columns = initial + [full] + [a & b for a, b in controls]
    width = len(columns)
    pivots = {}
    for i, col in enumerate(columns):
        insert(pivots, ((col & common) << width) | (1 << i))
    assert min(pivots) > width, "dependent features require a different search"

    def normal(x):
        v = (x & common) << width
        for bit, row in echelon:
            if v & bit:
                v ^= row
        return v >> 47

    echelon = [(1 << (bit - 1), pivots[bit]) for bit in sorted(pivots, reverse=True)]
    masks = [0] * len(controls)
    for j, out in enumerate(target[11:46]):
        coeff = normal(out)
        assert coeff.bit_length() <= len(controls)
        while coeff:
            bit = coeff & -coeff
            masks[bit.bit_length() - 1] |= 1 << j
            coeff ^= bit

    @lru_cache(None)
    def images(a):
        return [normal(a & x) for x in columns[:129]]

    counts = {3: 0, 4: 0}
    best = {3: 0, 4: 0}
    matches = []
    for group in groups(masks) if first_step is None else first_step:
        size = len(group)
        counts[size] += 1
        terms = [v for i in group for v in controls[i]]
        selected = sum(1 << i for i in group)
        keep = selected | (-1 << len(controls))
        found = {}
        current = [0] * 129
        dependencies = [normal(x) & selected for x in terms]
        required = 0
        # Gray-code traversal of the first control. The second control is
        # any linear combination of the 47 inputs and first 82 products.
        for step in range(1, 1 << len(terms)):
            changed = (step & -step).bit_length() - 1
            delta = images(terms[changed])
            current = [a ^ b for a, b in zip(current, delta)]
            required ^= dependencies[changed]
            if first_step is not None and required:
                continue
            basis = {}
            for j, v in enumerate(current):
                if first_step is not None and j - 47 in group:
                    continue
                insert(basis, v & keep)
            odd = 0
            for bit, v in basis.items():
                if bit > len(controls):
                    continue
                if v.bit_count() % 2:
                    if not odd:
                        odd = v
                        continue
                    v ^= odd
                insert(found, v)
            if len(found) >= size - 1:
                matches.append(group)
                break
        best[size] = max(best[size], len(found))
    images.cache_clear()
    return dict(slot=slot, common_rows=common.bit_count(), groups=counts,
                best_rank=best, candidates=matches)


def run(archive):
    with zipfile.ZipFile(archive) as src:
        params = np.load(io.BytesIO(src.read("dfthcsos/submission.npz")))
        words = params["angle_words"]
        unused = unused_angles(words, params["tree_edges"])
        for slot in range(15):
            result = scan(src, slot, words, unused)
            if result["candidates"]:
                for all_rows, key in [(False, "first_step"), (True, "first_step_all_rows")]:
                    result[key] = scan(src, slot, words, unused,
                                       first_step=result["candidates"], all_rows=all_rows)
            print(json.dumps(result), flush=True)


if __name__ == "__main__":
    run(sys.argv[1])
