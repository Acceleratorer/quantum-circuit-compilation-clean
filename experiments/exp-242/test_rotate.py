"""Check the official augmented norm and orthogonal covariance invariants."""
import numpy as np
from rotate import augment,unpack,norm,optimize


def check():
    rng = np.random.default_rng(242)
    w = rng.normal(size=(2,7,4))
    offset = rng.normal(size=(2,4))
    x = augment(w,offset)
    np.testing.assert_allclose(norm(x),np.sum((np.abs(w).sum(1)+np.abs(offset+w.sum(1)))**2)/4)
    # Regression: the former offset-only stack gives a different objective.
    assert not np.isclose(norm(x),norm(np.concatenate([w,offset[:,None,:]],axis=1)))
    old_w,old_offset = unpack(x)
    np.testing.assert_allclose(old_w,w)
    np.testing.assert_allclose(old_offset,offset)
    rotated,records = optimize(x,30)
    a,b = unpack(rotated)
    for k in range(2):
        original = np.vstack([w[k],offset[k]])
        updated = np.vstack([a[k],b[k]])
        np.testing.assert_allclose(original@original.T,updated@updated.T,atol=1e-11)
    assert norm(rotated)<=norm(x)+1e-10
    assert any(row['accepted'] for row in records)
    print('PASS: official norm regression, roundtrip, covariance invariants and monotonic rotations')


if __name__=='__main__': check()
