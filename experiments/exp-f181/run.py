"""Run with OPENBLAS_NUM_THREADS=1 and python -m experiments.exp-f181.run."""
import json
from pathlib import Path

import numpy as np
from scipy.optimize import linprog

from src.chemistry.assignment import margins, spectrum
from src.chemistry.inputs import inputs, stage, verify


def main():
    model, arrays, source = inputs()
    h = arrays['H2_I'].ravel().copy()
    baseline = model.evaluate(h)[0]
    initial = spectrum(model, h)[-1]
    v = np.random.default_rng(180).normal(size=h.size)
    v /= np.linalg.norm(v)
    changes = {str(t): [int(np.sum(initial != spectrum(model, h+s*t*v)[-1]))
                        for s in (-1, 1)] for t in (1e-6, 1e-7, 1e-8, 1e-9)}
    history = []
    radius = 1e-6
    for _ in range(30):
        values, jac = model.evaluate(h)
        m, grad = margins(model, h)
        slack = np.r_[values[1]-verify.E_GAP_FLOOR-2e-11,
                      (0.02-2e-11)**2-values[2], m * 0.8]
        rows = np.vstack([jac[1], -jac[2], grad])
        scale = abs(rows).max(axis=1)
        lp = linprog(jac[0], -rows/scale[:, None], slack/(radius*scale),
                     bounds=(-1, 1), method='highs')
        if not lp.success:
            raise RuntimeError(lp.message)
        for j in range(22):
            trial = h + radius * 0.5**j * lp.x
            score, gap, err = model.evaluate(trial)[0]
            if (gap > verify.E_GAP_FLOOR+1e-11 and err < (0.02-1e-11)**2
                    and score < values[0] - 1e-10
                    and np.array_equal(spectrum(model, trial)[-1], initial)):
                h = trial
                history.append([radius, j, float(score)])
                radius = min(1e-4, radius * 2**(1-j))
                break
        else:
            break
    best = model.evaluate(h)[0]
    report = dict(initial=baseline.tolist(), assignment_changes=changes,
                  accepted=history, best=best.tolist(),
                  gain=float(np.sqrt(baseline[0])-np.sqrt(best[0])))
    stage(Path(__file__).resolve().parent, arrays, source, h, report)
    print(json.dumps(report, indent=2))


if __name__ == '__main__':
    main()
