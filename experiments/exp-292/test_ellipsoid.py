"""Independent feasibility and first-order support checks on random ellipsoids."""
import numpy as np
from ellipsoid import support_step

rng=np.random.default_rng(292)
for _ in range(30):
    m=rng.normal(size=(4,4));g=m.T@m+np.eye(4)
    linear=rng.normal(size=4);gradient=rng.normal(size=4)
    initial=4.+linear@np.linalg.solve(g,linear);limit=5.
    step,_=support_step(initial,linear,g,gradient,limit)
    np.testing.assert_allclose(initial+2*linear@step+step@g@step,limit,atol=1e-11)
    normal=linear+g@step
    factor=-(gradient@normal)/(normal@normal)
    assert factor>0
    np.testing.assert_allclose(gradient+factor*normal,0,atol=1e-10)
    directions=rng.normal(size=(100,4));directions/=np.linalg.norm(directions,axis=1,keepdims=True)
    center=-np.linalg.solve(g,linear)
    radius=np.sqrt(limit-initial+linear@np.linalg.solve(g,linear))
    samples=center+radius*np.linalg.solve(np.linalg.cholesky(g).T,directions.T).T
    assert np.min(samples@gradient)>=step@gradient-1e-10
print('PASS: 30 ellipsoid boundary/KKT checks and 3000 independent feasible support comparisons')
