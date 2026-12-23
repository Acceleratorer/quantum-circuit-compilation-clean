"""Check tensor, shift and normalization under column partition and zero padding."""
import numpy as np
from split import split


def check():
    rng=np.random.default_rng(263);r,b,c,n=2,3,5,4
    p=dict(W=rng.normal(size=(r,b,c)),H2_I=rng.normal(size=(r,c)),
           U=rng.normal(size=(r,b,n)),angle_words=rng.integers(0,128,size=(n+r*b,n-1)),fixed=np.array([3.]))
    x=np.einsum('rbc,rbp,rbq->rcpq',p['W'],p['U'],p['U'])
    tensor=np.einsum('rcpq,rctu->pqtu',x,x)
    shift=np.einsum('rc,rcpq->pq',p['H2_I'],x)
    norm=np.sum((np.abs(p['W']).sum(axis=1)+np.abs(p['H2_I']))**2)
    for parts in (1,2,3,5):
        q=split(p,parts)
        y=np.einsum('rbc,rbp,rbq->rcpq',q['W'],q['U'],q['U'])
        np.testing.assert_allclose(np.einsum('rcpq,rctu->pqtu',y,y),tensor,atol=1e-11)
        np.testing.assert_allclose(np.einsum('rc,rcpq->pq',q['H2_I'],y),shift,atol=1e-11)
        np.testing.assert_allclose(np.sum((np.abs(q['W']).sum(axis=1)+np.abs(q['H2_I']))**2),norm,atol=1e-11)
        np.testing.assert_array_equal(q['fixed'],p['fixed'])
        np.testing.assert_array_equal(q['angle_words'][:n],p['angle_words'][:n])
    print('PASS: four partitions, tensors, shifts, augmented norm, padding and fixed prefix')


if __name__=='__main__':check()
