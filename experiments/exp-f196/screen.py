"""Estimate paired-term costs from mixed ranks on alternate address splits."""
from importlib import import_module
from itertools import combinations
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
base = import_module('experiments.exp-f194.build')


def ranks(coeff, mask, split=False):
    lo = [i for i in range(1, len(coeff)) if i & mask == i]
    hi = [i for i in range(1, len(coeff)) if not i & mask]
    cache = len(lo) + len(hi) - 11
    if split:
        low_cost = sum(x.bit_count() > 1 for x in lo)
        chunks = []
        shared = {x for x in hi if x.bit_count() == 2}
        rest = [x for x in hi if x.bit_count() >= 3]
        for start in range(0, len(rest), 82-low_cost-len(shared)):
            chunk = rest[start:start+82-low_cost-len(shared)]
            chunks.append(chunk)
        # Optimistic. Ignore nonlocal dependencies and extra product generation.
        groups = [[x for x in hi if x.bit_count() < 3] + chunks[0], *chunks[1:]]
    else:
        groups = [hi]
    total = cache
    minimum_pair_rank = None
    for group in groups:
        cols = set()
        for j in range(35):
            col = tuple(sum(((coeff[x | y] >> j) & 1) << i for i, y in enumerate(group)
                            if x | y < len(coeff)) for x in lo)
            if any(col):
                cols.add(col)
        total += sum((len(base.factor(col))+1)//2 for col in cols)
        if mask == 15:
            minimum_pair_rank = min(len(base.factor([a ^ b for a,b in zip(u,v)]))
                                    for u,v in combinations(cols, 2))
    return cache, total, minimum_pair_rank


def main():
    family = base.loader.load()
    results = []
    for k, pair in enumerate(base.loader.paired_states(family)):
        coeff = base.anf([base.audit.word(pair, i) ^ base.audit.word(pair, i+base.loader.N)
                          for i in range(base.loader.N)], 11)
        cache, streamed, _ = ranks(coeff, 7, True)
        _, baseline, pair_rank = ranks(coeff, 15)
        candidates = []
        for bits in combinations(range(11), 4):
            mask = sum(1 << j for j in bits)
            count = sum(not (x & mask) or (x & mask) == x for x in range(1, len(coeff))) - 11
            if count <= 82:
                candidates.append((ranks(coeff, mask)[1], mask))
        results.append(dict(k=k, stream_cache=cache, optimistic_stream=streamed,
                            baseline=baseline, minimum_pair_rank=pair_rank,
                            feasible_splits=len(candidates), best=min(candidates)))
        print(results[-1], flush=True)
    (HERE / 'screen.json').write_text(json.dumps(results, indent=2)+'\n')


if __name__ == '__main__':
    main()
