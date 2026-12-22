"""Optimize the DFTHC column representation without changing its Gram matrix."""
from itertools import combinations

import numpy as np


def objective(weights):
    return float(np.square(np.abs(weights).sum(axis=-2)).sum() / 4)


def best_pair(x, y):
    """Find a quarter-turn minimum. Each nonzero row supplies a zero crossing.

    Expand the squared L1 norms into row pairs. Between crossings each pair
    contributes either a constant dot product or a nonnegative sinusoid of
    twice the angle, hence a concave function. Endpoints suffice.
    """
    radii = np.hypot(x, y)
    active = radii > 0
    if not active.any():
        return 0., 1., 0.
    c = x[active] / radii[active]
    s = y[active] / radii[active]
    a = np.abs(c[:, None] * x + s[:, None] * y).sum(axis=1)
    b = np.abs(c[:, None] * y - s[:, None] * x).sum(axis=1)
    costs = (a*a + b*b) / 4
    j = costs.argmin()
    old = (np.abs(x).sum()**2 + np.abs(y).sum()**2) / 4
    if costs[j] >= old:
        return 0., 1., 0.
    return float(old - costs[j]), float(c[j]), float(s[j])


def rotate(weights, sweeps=5, threshold=1e-13):
    weights = np.array(weights, dtype=np.float64, copy=True)
    if weights.ndim != 3 or not np.isfinite(weights).all():
        raise ValueError('expected finite rank-by-row-by-column weights')
    history = []
    for _ in range(sweeps):
        count = 0
        peak = 0.
        for block in weights:
            for i, j in combinations(range(block.shape[1]), 2):
                x, y = block[:, i], block[:, j]
                gain, c, s = best_pair(x, y)
                peak = max(peak, gain)
                if gain > threshold:
                    block[:, i], block[:, j] = c*x + s*y, c*y - s*x
                    count += 1
        history.append(dict(accepted=count, best_gain=peak, objective=objective(weights)))
        if not count:
            break
    return weights, history
