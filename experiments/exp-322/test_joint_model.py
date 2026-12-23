"""Independent dense tensor, full-coordinate finite differences and rank rotation."""
import numpy as np
from scipy.optimize import minimize
from joint_model import JointModel, truncate_ensembles

rng=np.random.default_rng(322)
r,b,c,n=2,3,2,4
raw=rng.normal(size=(r,b,n));weights=rng.normal(size=(r,c,b))
u=raw/np.linalg.norm(raw,axis=-1,keepdims=True)
a=rng.normal(size=(3,n,n));a=(a+a.swapaxes(-1,-2))/2
target4=np.zeros((n,n,n,n))
for matrix in a:target4+=np.einsum('ij,kl->ijkl',matrix,matrix)
i,j=np.tril_indices(n);scale=np.where(i==j,1.,np.sqrt(2.))
target=target4[i[:,None],j[:,None],i,j]*scale[:,None]*scale
model=JointModel(target,r,b,c,n);parameters=model.pack(weights,raw)
value,gradient=model.value_gradient(parameters)
predicted4=np.zeros_like(target4)
for group in range(r):
    for ensemble in range(c):
        matrix=np.zeros((n,n))
        for base in range(b):matrix+=weights[group,ensemble,base]*np.outer(u[group,base],u[group,base])
        predicted4+=np.einsum('ij,kl->ijkl',matrix,matrix)
np.testing.assert_allclose(value,.5*np.sum((predicted4-target4)**2),rtol=1e-12)
for k in range(len(parameters)):
    delta=np.zeros_like(parameters);delta[k]=2e-6
    numeric=(model.value_gradient(parameters+delta)[0]-model.value_gradient(parameters-delta)[0])/4e-6
    np.testing.assert_allclose(numeric,gradient[k],rtol=3e-6,atol=2e-6)
np.testing.assert_allclose(model.value_gradient(model.pack(weights,3*raw))[0],value,rtol=1e-13)
np.testing.assert_allclose(np.sum(gradient[model.weight_count:].reshape(raw.shape)*raw,axis=-1),0.,atol=1e-12)
rotated=truncate_ensembles(weights,raw,c)
old_x=model.forward(parameters)[-1];new_x=model.forward(model.pack(rotated,raw))[-1]
np.testing.assert_allclose(old_x.T@old_x,new_x.T@new_x,atol=1e-12)
try:model.value_gradient(model.pack(weights,np.zeros_like(raw)))
except ValueError:pass
else:raise AssertionError('Zero vector accepted')
exact=JointModel(old_x.T@old_x,r,b,c,n)
start=parameters+.01*rng.normal(size=parameters.size)
fit=minimize(exact.value_gradient,parameters,jac=True,method='L-BFGS-B',options={'maxiter':200,'gtol':1e-10,'ftol':1e-14})
assert fit.fun<1e-18,fit.message
print('PASS: dense four-index convention, every gradient coordinate, normalization/radial invariance, full-rank rotation, singular rejection and small joint fit')
