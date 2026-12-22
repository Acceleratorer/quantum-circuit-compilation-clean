"""Check the span floor against an independent Kronecker least-squares fit."""
import numpy as np
from span_gate import span_gate

rng = np.random.default_rng(290)
for _ in range(12):
    d = rng.normal(size=(8, 3))
    target = rng.normal(size=(8, 8))
    target = (target + target.T) / 2
    report = span_gate(d, target)
    design = np.kron(d, d)
    fit = design @ np.linalg.lstsq(design, target.ravel(), rcond=None)[0]
    np.testing.assert_allclose(report['relaxed_span_floor_Ha'], np.linalg.norm(fit - target.ravel()), atol=1e-10)
    w = rng.normal(size=(3, 2))
    x = d @ w
    assert report['relaxed_span_floor_Ha'] <= np.linalg.norm(x @ x.T - target) + 1e-10
print('PASS: 12 independent Kronecker least-squares span floors and feasible upper bounds')
