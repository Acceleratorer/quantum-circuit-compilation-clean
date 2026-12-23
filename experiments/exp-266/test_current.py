"""Direct finite-space checks and the current map's necessary switch bound."""
from pathlib import Path
import random

import numpy as np
from search_current import load_contracts, solver


def check():
    rng = random.Random(266)
    for _ in range(100):
        a, b = [[rng.randrange(64) for _ in range(5)] for _ in range(2)]
        attainable, valid = solver.options(a, b)
        for _ in range(50):
            u, v = rng.randrange(1, 64), rng.randrange(1, 64)
            if (u & v).bit_count() % 2:
                continue
            before = solver.rank(x ^ y for x, y in zip(a, b))
            after = solver.rank(x ^ y ^ (u if (x & v).bit_count() % 2 else 0)
                                for x, y in zip(a, b))
            predicted = (before - int(bool(valid >> v & 1) and (attainable[u] & v).bit_count() % 2)
                         if u in attainable else before + int(not (valid >> v & 1)))
            assert after == predicted
    vectors, _ = load_contracts(Path('tmp/exp265/contracts_full.json'))
    demands = solver.distances(vectors)
    fit = solver.milp(np.ones(len(solver.cp)), integrality=1,
                      constraints=solver.LinearConstraint(solver.matrix, demands, np.inf))
    assert fit.success and abs(fit.fun - 13) < 1e-6 and abs(fit.mip_dual_bound - 13) < 1e-6
    print('PASS: seeded rank-transition checks; current-source pairwise integer bound13')


if __name__ == '__main__':
    check()
