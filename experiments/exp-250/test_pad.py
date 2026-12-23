"""Check exact zero-weight padding on independent small weighted dyads."""
import numpy as np
from pad import padded


def check():
    rng = np.random.default_rng(250)
    for n,b in ((4,3),(7,7),(9,15)):
        u = rng.normal(size=(2,b,n))
        u /= np.linalg.norm(u,axis=-1,keepdims=True)
        w = rng.normal(size=(2,b,3))
        p = dict(U=u,W=w,H2_I=rng.normal(size=(2,3)),
                 angle_words=rng.integers(0,128,(n+2*b,n-1)))
        before = np.einsum('rbc,rbp,rbq->rcpq',w,u,u)
        for mode in ('zero','first','last'):
            q = padded(p,mode)
            after = np.einsum('rbc,rbp,rbq->rcpq',q['W'],q['U'],q['U'])
            np.testing.assert_allclose(before,after,atol=1e-12)
            np.testing.assert_array_equal(q['W'][:,:b],w)
            np.testing.assert_array_equal(q['W'][:,-1],np.zeros((2,3)))
            np.testing.assert_array_equal(q['angle_words'][:n],p['angle_words'][:n])
            np.testing.assert_array_equal(q['angle_words'][n:].reshape(2,b+1,n-1)[:,:b],
                                          p['angle_words'][n:].reshape(2,b,n-1))
            np.testing.assert_array_equal(q['H2_I'],p['H2_I'])
    print('PASS: 9 zero-weight padding cases, physical factors and retained words')


if __name__=='__main__': check()
