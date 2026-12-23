"""Independent small phase fit, exact angle serialization and zeroing checks."""
from fractions import Fraction
import numpy as np
from fit import fit,residuals,candidate_text,UNIT


def check():
    features=np.array([[0,0],[0,1],[1,0],[1,1]],dtype=np.uint8)
    error=np.array([0.,2.,-1.,1.])*UNIT
    tol=np.ones(4)*4*UNIT
    delta,record=fit(features,error,tol,np.array([0.,0.]))
    assert delta is not None and record['status']=='full_feature_domain_checked'
    assert residuals(features,delta,error,tol).min()>=4*UNIT-1e-20
    np.testing.assert_allclose(delta,[1.,-2.],atol=1e-8)
    text='Z_POW q0 1.5\nZ_POW q1 0.125\n'
    changed=candidate_text(text,[0,1],np.array([1.,0.]),(1,))
    assert 'q1' not in changed
    assert Fraction(changed.split()[2])==Fraction(3,2)+2*Fraction.from_float(UNIT)
    print('PASS: independent minimax phase fit, fullscan, exact serialization and rotation deletion')


if __name__=='__main__':check()
