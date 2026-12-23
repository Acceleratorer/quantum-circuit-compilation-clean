"""Run with OPENBLAS_NUM_THREADS=1 and python -m experiments.exp-f180.run."""
import json
from pathlib import Path

import numpy as np
from scipy.optimize import minimize

from src.chemistry.inputs import inputs, stage, verify


def main():
    calc, arrays, source = inputs()
    h = arrays['H2_I'].ravel()
    initial, jac = calc.evaluate(h)
    np.testing.assert_allclose(initial, [46.862092554506326**2, 3.914898000039102,
                                         0.01999999996099892**2], rtol=1e-9)
    v = np.random.default_rng(180).normal(size=h.size)
    v /= np.linalg.norm(v)
    steps = [1e-6, 1e-7, 1e-8, 1e-9, 1e-10]
    samples = [(calc.evaluate(h+t*v)[0] - calc.evaluate(h-t*v)[0])/(2*t) for t in steps]
    fd = np.array([samples[0][0], samples[0][1], samples[-1][2]])
    np.testing.assert_allclose(fd, jac @ v, atol=1e-5, rtol=1e-5)
    best = [initial[0], h.copy()]
    minimum = verify.E_GAP_FLOOR + 3e-11
    limit = (0.02 - 3e-11)**2
    cache = [None, None]

    def evaluate(z):
        if not np.array_equal(z, cache[0]):
            trial = h + z * 0.001
            values, grads = calc.evaluate(trial)
            if values[0] < best[0] and values[1] >= minimum and values[2] <= limit:
                best[:] = [values[0], trial.copy()]
            cache[:] = [z.copy(), (values, grads*0.001)]
        return cache[1]

    def fun(z):
        val, grad = evaluate(z)
        return (val[0]-initial[0])*100, grad[0]*100

    def constraints(z):
        val, grad = evaluate(z)
        return np.array([(val[1]-minimum)*1000, (limit-val[2])*1e5]), grad[1:]*np.array([[1000], [-1e5]])

    res = minimize(fun, np.zeros_like(h), jac=True, method='SLSQP',
                   constraints=dict(type='ineq', fun=lambda z: constraints(z)[0],
                                    jac=lambda z: constraints(z)[1]),
                   options=dict(maxiter=100, ftol=1e-11))
    report = dict(initial=initial.tolist(), gradient_error=abs(fd-jac@v).tolist(),
                  error_slopes=[float(a[2]) for a in samples], optimizer=res.message, iterations=int(res.nit),
                  best=calc.evaluate(best[1])[0].tolist(), gain=float(np.sqrt(initial[0])-np.sqrt(best[0])))
    stage(Path(__file__).resolve().parent, arrays, source, best[1], report)
    print(json.dumps(report, indent=2))


if __name__ == '__main__':
    main()
