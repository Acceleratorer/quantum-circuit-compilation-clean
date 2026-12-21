"""Independent weighted tensor invariance and invalid permutation checks."""
import numpy as np
from reorder import reorder,orders


def check():
    rng = np.random.default_rng(1251)
    r,b,n,c = 3,7,6,4
    p = dict(U=rng.normal(size=(r,b,n)),W=rng.normal(size=(r,b,c)),
             angle_words=rng.integers(0,128,size=(n+r*b,n-1)),H2_I=rng.normal(size=(r,c)))
    tensor = np.einsum('rbc,rbp,rbq->rcpq',p['W'],p['U'],p['U'])
    count = 0
    for _,order in orders(p['angle_words'],r,b,n):
        q = reorder(p,order)
        np.testing.assert_allclose(np.einsum('rbc,rbp,rbq->rcpq',q['W'],q['U'],q['U']),tensor,atol=1e-12)
        np.testing.assert_array_equal(q['angle_words'][:n],p['angle_words'][:n])
        np.testing.assert_array_equal(q['H2_I'],p['H2_I'])
        inverse = np.argsort(order,axis=1)
        restored = reorder(q,inverse)
        for key in p: np.testing.assert_array_equal(restored[key],p[key])
        count += 1
    try: reorder(p,np.zeros((r,b),dtype=int))
    except AssertionError: pass
    else: raise AssertionError('Duplicate leaf indices accepted')
    print(f'PASS: {count} permutations, tensor invariance, inverse mapping, duplicate rejection')


if __name__=='__main__': check()
