"""Independent norm, dense residual and derivative checks for group scaling."""
import numpy as np
from rescale import norm_model,error_model

rng=np.random.default_rng(291)
for case in range(20):
    w=rng.normal(size=(3,4,2))
    offset=rng.normal(size=(3,2))
    a=rng.uniform(.8,1.2,size=3)
    s=np.sqrt(a)
    value,gradient,gap,lam=norm_model(a,w,offset,2.,3.)
    ww=w*s[:,None,None]; oo=offset/s[:,None]
    direct_lam=2.+np.sum((np.abs(ww).sum(1)+np.abs(oo+ww.sum(1)))**2)/4
    direct_gap=3.+.5*np.sum(oo**2)
    np.testing.assert_allclose(value,direct_gap*(2*direct_lam-direct_gap),atol=1e-10)
    x=rng.normal(size=(3,2,6))
    target=rng.normal(size=(6,6)); target=(target+target.T)/2
    tensors=x.transpose(0,2,1)@x
    residual=tensors.sum(0)-target
    gram=np.einsum('rij,sij->rs',tensors,tensors)
    linear=np.einsum('rij,ij->r',tensors,residual)
    err,derivative=error_model(a,np.sum(residual**2),linear,gram)
    np.testing.assert_allclose(err,np.sum((np.einsum('r,rij->ij',a,tensors)-target)**2),atol=1e-10)
    for k in range(3):
        step=np.eye(3)[k]*1e-6
        numerical=(norm_model(a+step,w,offset,2.,3.)[0]-norm_model(a-step,w,offset,2.,3.)[0])/2e-6
        np.testing.assert_allclose(gradient[k],numerical,atol=1e-7,rtol=1e-7)
        numerical=(error_model(a+step,np.sum(residual**2),linear,gram)[0]-error_model(a-step,np.sum(residual**2),linear,gram)[0])/2e-6
        np.testing.assert_allclose(derivative[k],numerical,atol=1e-6,rtol=1e-7)
    np.testing.assert_allclose((x*s[:,None,None])*(offset/s[:,None])[:,:,None],x*offset[:,:,None],atol=1e-12)
print('PASS: 20 dense norm/residual models, 120 scalar derivatives, inverse-offset invariance')
