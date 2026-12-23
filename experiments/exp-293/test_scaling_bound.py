"""Dense scalar minima and independent ellipsoid coordinate extrema."""
import numpy as np
from scaling_bound import group_minimum,intervals

rng=np.random.default_rng(293)
for offset,expected_a,expected_value in [(-1.,1.,.25),(1.,.5,2.)]:
    value,arg=group_minimum(np.ones((1,1)),np.array([offset]),.3,2.)
    np.testing.assert_allclose([arg,value],[expected_a,expected_value],atol=1e-12)
assert group_minimum(np.zeros((2,2)),np.zeros(2),.3,2.)==(0.,.3)
for _ in range(30):
    w=rng.normal(size=(5,4));v=rng.normal(size=4)
    lo,hi=.3,2.
    minimum,arg=group_minimum(w,v,lo,hi)
    grid=np.linspace(lo,hi,10001)
    absolute=np.abs(w).sum(0);signed=w.sum(0)
    values=np.sum((grid[:,None]*absolute+np.abs(v+grid[:,None]*signed))**2,axis=1)/(4*grid)
    assert lo<=arg<=hi and minimum<=values.min()+1e-10
    direct=np.sum((arg*absolute+np.abs(v+arg*signed))**2)/(4*arg)
    np.testing.assert_allclose(minimum,direct,atol=1e-12)
    m=rng.normal(size=(4,4));g=m.T@m+np.eye(4);b=rng.normal(size=4)
    initial=2.+b@np.linalg.solve(g,b);limit=3.
    lower,upper=intervals(initial,b,g,limit)
    center=-np.linalg.solve(g,b)
    for k in range(4):
        direction=np.linalg.solve(g,np.eye(4)[k]);direction/=np.sqrt(direction@g@direction)
        for sign,bound in [(-1,lower[k]),(1,upper[k])]:
            d=center+sign*direction
            np.testing.assert_allclose(1+d[k],bound,atol=1e-11)
            np.testing.assert_allclose(initial+2*b@d+d@g@d,limit,atol=1e-11)
print('PASS: kink/interior/zero minima; 30 minima versus 300030 scalar samples; 240 ellipsoid marginal extrema')
