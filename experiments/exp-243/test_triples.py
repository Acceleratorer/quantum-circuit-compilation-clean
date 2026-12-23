"""Verify finite perturbations retain the Chemistry covariance and lower cost."""
import numpy as np
from triples import search,descend,norm


def check():
    rng = np.random.default_rng(243)
    original = rng.normal(size=(2,11,5))
    updated,records = search(original,trials=8,restarts=2,seed=243)
    assert sum(len(row['accepted']) for row in records)>0
    assert all(row['attempts']==16 for row in records)
    for before,after in zip(original,updated):
        np.testing.assert_allclose(before@before.T,after@after.T,atol=1e-10)
        assert norm(after)<=norm(before)+1e-10
    np.testing.assert_array_equal(descend(np.zeros((7,3))),np.zeros((7,3)))
    print('PASS: finite rotation search, attempt counts, covariance, monotonicity and zero input')


if __name__=='__main__': check()
