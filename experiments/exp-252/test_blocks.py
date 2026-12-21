"""Check multi-column rotations independently on small dense dyads."""
import numpy as np
from blocks import search,norm


def check():
    rng = np.random.default_rng(252)
    x = rng.normal(size=(2,9,8))
    y,records = search(x,schedule=((4,2),(8,1)),restarts=2,steps=15)
    assert any(stage['accepted'] for row in records for stage in row['stages'])
    for before,after,row in zip(x,y,records):
        np.testing.assert_allclose(before@before.T,after@after.T,atol=1e-10)
        assert norm(after)<=norm(before)+1e-10
        assert sum(stage['attempts'] for stage in row['stages'])==6
    zero = np.zeros((1,5,8))
    z,rows = search(zero,schedule=((4,1),(8,1)),restarts=1,steps=2)
    np.testing.assert_array_equal(z,zero)
    assert not any(stage['accepted'] for row in rows for stage in row['stages'])
    print('PASS: width4/8 rotations, covariance, improvement, counts and zero input')


if __name__=='__main__': check()
