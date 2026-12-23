"""Converged small dual equals direct finite grouped least-squares residual."""
import contextlib
import io
import numpy as np
from scipy.linalg import solve_triangular
from pcg import bounded_pcg


def main():
    rng=np.random.default_rng(272)
    for _ in range(20):
        e=rng.normal(size=(8,5));groups=np.array([0,0,1,1,2])
        target=rng.normal(size=(8,8));target=(target+target.T)/2
        q,r=np.linalg.qr(e,mode='reduced');a=q.T@target@q
        outside2=float(np.linalg.norm(target-q@a@q.T)**2)
        y=solve_triangular(r.T,np.eye(5),lower=True)
        h=y.T@y;off=groups[:,None]!=groups[None,:]
        c=np.where(off,y.T@a@y,0.)
        with contextlib.redirect_stdout(io.StringIO()):
            m,record=bounded_pcg(h,c,groups,max_iterations=100,seconds=5.)
        d=y@m@y.T
        lower=np.sqrt(outside2+np.sum(a*d)**2/np.sum(d*d))
        features=[]
        for i in range(5):
            for j in range(i,5):
                if groups[i]==groups[j]:
                    features.append(((np.outer(e[:,i],e[:,j])+np.outer(e[:,j],e[:,i]))/2).ravel())
        design=np.array(features).T
        coef=np.linalg.lstsq(design,target.ravel(),rcond=None)[0]
        direct=np.linalg.norm(target.ravel()-design@coef)
        np.testing.assert_allclose(lower,direct,rtol=1e-8,atol=1e-9)
        assert record['best_monitor']['true_relative_residual']<1e-7
        assert np.max(np.abs((r.T@d@r)[~off]))<1e-10
    print('PASS:20 converged PCG duals equal direct grouped least-squares residuals; orthogonality')


if __name__=='__main__':main()
