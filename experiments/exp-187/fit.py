"""Solve restricted phase fits, adding the worst omitted inputs until certified."""
import json
from pathlib import Path
import sys

import numpy as np
from scipy.optimize import linprog

sys.path.insert(0, str(Path(__file__).resolve().parent))
from extract import HERE, OUT, SPEC, load, reconstruct, v

SCALE = 1e12


def fit(matrix, error, tol, active, bounds):
    n = matrix.shape[1]
    for step in range(100):
        a = matrix[active].astype(float)
        rhs = np.r_[tol[active]-error[active], tol[active]+error[active]]
        constraints = np.column_stack((np.vstack((a, -a)), np.ones(len(rhs))))
        sol = linprog(np.r_[np.zeros(n), -1], A_ub=constraints, b_ub=rhs,
                      bounds=bounds + [(None, None)], method='highs')
        if not sol.success:
            raise RuntimeError(sol.message)
        delta = sol.x[:-1]
        slack = tol - np.abs(error + matrix @ delta)
        upper = float(sol.x[-1])
        lower = float(slack.min())
        if upper - lower < 1e-6 or upper < 0:
            return dict(upper=upper, lower=lower, x=int(slack.argmin()+1),
                        rounds=step+1, constraints=len(active)), delta, active
        worst = np.argpartition(slack, min(255, len(slack)-1))[:256]
        active = np.union1d(active, worst)
    raise RuntimeError('constraint generation failed to converge')


def main():
    _, _, _, angles = load()
    tags = np.load(OUT / 'tags.npy')
    xs = np.arange(1, SPEC.max_x+1, dtype=np.uint64)
    target, tolerance = v.reference_values(SPEC, xs)
    error = (reconstruct(tags, angles) - target).view(np.int64) * (SCALE / 2**64)
    tol = tolerance * (SCALE / 2**64)
    slack = tol - np.abs(error)
    assert slack.min() > 0
    rot = [i for i, a in enumerate(angles) if v.z_pow_class(a) == 'rotation']
    matrix = np.empty((len(xs), len(rot)), dtype=np.float32, order='F')
    for j, i in enumerate(rot):
        matrix[:, j] = (tags >> np.uint64(62-i)) & np.uint64(1)
    active = np.union1d(np.argpartition(slack, 1023)[:1024], np.arange(0, len(xs), 4096))
    bounds = [(-10000, 10000)] * len(rot)
    results = dict(inputs=len(xs), check=json.loads((OUT / 'check.json').read_text()),
                   baseline=float(slack.min()), baseline_x=int(slack.argmin()+1), removals=[])
    print(results, flush=True)
    best, delta, active = fit(matrix, error, tol, active, bounds)
    results['joint'] = best
    print(best, flush=True)
    np.save(OUT / 'delta.npy', delta)
    for j in sorted(range(len(rot)), key=lambda k: abs(angles[rot[k]]))[:5]:
        fixed = bounds.copy()
        shift = -float(angles[rot[j]]) * SCALE / 2
        fixed[j] = (shift, shift)
        report, change, _ = fit(matrix, error, tol, active, fixed)
        report.update(site=rot[j], shift=shift)
        print(report, flush=True)
        results['removals'].append(report)
        if report['lower'] > 0:
            np.save(OUT / f'drop{rot[j]}.npy', change)
    (HERE / 'results.json').write_text(json.dumps(results, indent=2) + '\n')


if __name__ == '__main__':
    main()
