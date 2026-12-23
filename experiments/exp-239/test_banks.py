"""Compare grouped update costs and mixed-cell invariance with direct algebra."""
import numpy as np
import sys
import json
import zipfile
import io
from scipy.linalg import block_diag
from banks import terms,exact,cells
from banks import initialize


def check():
    rng = np.random.default_rng(239)
    for _ in range(100):
        x = rng.normal(size=(5,9))
        v = rng.normal(size=(5,3))
        d = rng.normal(size=(3,9))
        a = rng.normal(size=(9,9))
        target = a+a.T
        residual = target-x.T@x
        updated = x+v@d
        change = updated.T@updated-x.T@x
        y,h = v.T@x,v.T@v
        norm,quad = terms(d,y,h)
        np.testing.assert_allclose(norm,(change*change).sum(),atol=1e-9)
        expected = np.linalg.norm(target-updated.T@updated)**2-np.linalg.norm(residual)**2
        actual = exact(d,y,h,residual)
        np.testing.assert_allclose(actual,expected,atol=1e-8)
        bound = norm-4*np.sum(d*(y@residual))-2*np.linalg.norm(residual)*np.sqrt(quad)
        assert actual>=bound-1e-8
    before = rng.integers(0,128,(83,11))
    after = before.copy()
    for bank in (0,2,5):
        after[16*bank:min(16*bank+16,len(after)),4] ^= 2
    for a,b in zip(cells(before),cells(after)):
        np.testing.assert_array_equal(a,b)


def check_real(archive,verifier_dir,previous):
    _,_,u,w,target,initial = initialize(archive,verifier_dir,previous)
    from scoreinfra.dfthc_math import reconstruct_u_vectors
    with zipfile.ZipFile(archive) as z:
        p = dict(np.load(io.BytesIO(z.read('dfthcsos/submission.npz'))))
    words = p['angle_words'][76:]
    i,j = np.tril_indices(76)
    scale = np.where(i==j,1.,np.sqrt(2.))
    def phi(v): return v[:,i]*v[:,j]*scale
    leaves = phi(u.reshape(-1,76))
    weights = block_diag(*w)
    x = weights.T@leaves
    residual = target-x.T@x
    np.testing.assert_allclose(np.linalg.norm(residual),initial,atol=1e-9)
    records = []
    for bank,col,bit in [(5,0,0),(40,32,2),(76,74,5)]:
        ids = np.arange(16*bank,min(16*bank+16,1219))-76
        trial = words[ids].copy()
        trial[:,col] ^= 1<<bit
        d = phi(reconstruct_u_vectors(trial/64,p['tree_edges']))-leaves[ids]
        v = weights[ids].T
        y,h = v.T@x,v.T@v
        norm,quad = terms(d,y,h)
        lower = norm-4*np.sum(d*(y@residual))-2*np.linalg.norm(residual)*np.sqrt(quad)
        actual = exact(d,y,h,residual)
        newx = x+v@d
        direct = np.linalg.norm(target-newx.T@newx)**2-np.linalg.norm(residual)**2
        np.testing.assert_allclose(actual,direct,atol=1e-10)
        assert actual>=lower-1e-12
        records.append(dict(bank=bank,column=col,bit=bit,delta=actual,lower=lower))
    print(json.dumps(records,indent=2))


if __name__=='__main__':
    check()
    if len(sys.argv)>1: check_real(*sys.argv[1:])
