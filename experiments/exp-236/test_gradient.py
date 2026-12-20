"""Finite differences on independent small normalized-vector problems."""
import numpy as np
from continuous import Model


def check():
    rng = np.random.default_rng(236)
    for _ in range(12):
        source = rng.normal(size=(4,10))
        target = source.T@source
        model = Model(target,4,(2,3,2),weight_scale=1.7)
        y = model.pack(rng.normal(size=(2,3,4)),rng.normal(size=(2,3,2)))
        value,gradient = model.evaluate(y)
        np.testing.assert_allclose(4*value,model.direct_error(y)**2,rtol=1e-12)
        for j in range(len(y)):
            shift = np.zeros_like(y)
            shift[j] = 1e-5
            numeric = (model.evaluate(y+shift)[0]-model.evaluate(y-shift)[0])/2e-5
            np.testing.assert_allclose(gradient[j],numeric,rtol=2e-6,atol=1e-7)


if __name__=='__main__':
    check()
