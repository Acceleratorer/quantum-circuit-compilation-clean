"""Distinguish exact triangle-bound attainment from mere numerical proximity."""
import numpy as np
from certificate import sign_certificate


def check():
    coherent = np.array([[[1.,2.],[-3.,-4.],[0.,0.]]])
    assert sign_certificate(coherent)['all_groups_attain_bound_exactly']
    conflict = np.array([[[1.,1.],[1.,-1.]]])
    report = sign_certificate(conflict)
    assert not report['all_groups_attain_bound_exactly']
    assert report['groups'][0]['conflicting_ordered_pairs']==2
    assert report['current_h2']>report['gram_lower_h2']
    # Tiny stored nonzeros must not disappear behind an arbitrary tolerance.
    tiny = np.array([[[1.,1e-200],[1.,-1e-200]]])
    assert not sign_certificate(tiny)['all_groups_attain_bound_exactly']
    subnormal = np.nextafter(0.,1.)
    assert not sign_certificate(np.array([[[1.,subnormal],[1.,-subnormal]]]))['all_groups_attain_bound_exactly']
    assert sign_certificate(np.zeros((2,3,4)))['all_groups_attain_bound_exactly']
    rng = np.random.default_rng(252)
    for _ in range(15):
        a = rng.integers(-3,4,size=(1,5,6)).astype(float)
        flags = sign_certificate(a)
        products = a[0,:,None,:]*a[0,None,:,:]
        direct = int(np.count_nonzero(np.any(products>0,axis=-1)&np.any(products<0,axis=-1)))
        assert flags['groups'][0]['conflicting_ordered_pairs']==direct
        assert flags['current_h2']>=flags['gram_lower_h2']-1e-12
    print('PASS: coherent/conflicting/zero/tiny inputs, 15 exact brute-force comparisons')


if __name__=='__main__': check()
