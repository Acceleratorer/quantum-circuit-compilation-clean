"""Finite differences of only the fixed-vector model's scaled W suffix."""
import numpy as np
from refit import WeightOnlyModel


def main():
    rng=np.random.default_rng(283)
    for _ in range(5):
        u=rng.normal(size=(2,3,5));u/=np.linalg.norm(u,axis=-1,keepdims=True)
        w=rng.normal(size=(2,3,2));target=rng.normal(size=(15,15));target=(target+target.T)/2
        fixed=WeightOnlyModel(target,u,w);z=fixed.initial.copy();prefix=fixed.prefix.copy()
        value,gradient=fixed.evaluate(z)
        for index in range(len(z)):
            delta=np.zeros_like(z);delta[index]=1e-6
            plus=fixed.evaluate(z+delta)[0];minus=fixed.evaluate(z-delta)[0]
            np.testing.assert_allclose(gradient[index],(plus-minus)/2e-6,atol=2e-7,rtol=3e-6)
        np.testing.assert_array_equal(prefix,fixed.prefix)
        np.testing.assert_allclose(np.sqrt(4*value),fixed.direct_error(z),atol=1e-10)
    print('PASS:60 scaled W finite differences; immutable U prefix; direct objective agreement')


if __name__=='__main__':main()
