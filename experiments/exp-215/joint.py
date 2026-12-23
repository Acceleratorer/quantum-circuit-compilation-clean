"""Find a simultaneous infinitesimal rotation by minimizing the directional derivative."""
from scipy.optimize import linprog
from scipy.sparse import coo_matrix, eye, bmat
from scipy.linalg import expm
import numpy as np


def direction(x):
    i, j = np.triu_indices(x.shape[1], 1)
    norm = np.abs(x).sum(0)
    g = x.T @ (np.sign(x)*norm)
    grad = g[i,j]-g[j,i]
    row, col = np.where(x == 0)
    indices = np.zeros((len(norm),len(norm)),dtype=int)
    indices[i,j] = indices[j,i] = np.arange(len(i))
    k = np.arange(len(norm))[None,:]
    data = x[row]*np.sign(col[:,None]-k)*norm[col,None]
    A = coo_matrix((data.ravel(),(np.repeat(np.arange(len(row)),len(norm)),
                                   indices[col].ravel())),shape=(len(row),len(i))).tocsr()
    A.eliminate_zeros()
    I = eye(len(row))
    result = linprog(np.r_[grad,np.ones(len(row))],bmat([[A,-I],[-A,-I]]),
                     np.zeros(2*len(row)),bounds=(-1,1),method="highs-ipm")
    assert result.success, result.message
    H = np.zeros_like(g)
    H[i,j] = result.x[:len(i)]
    return result.fun, H-H.T


if __name__ == "__main__":
    import io, sys, zipfile
    with zipfile.ZipFile(sys.argv[1]) as z:
        p = dict(np.load(io.BytesIO(z.read("dfthcsos/submission.npz"))))
    for k,x in enumerate(np.concatenate([p["W"],p["H2_I"][:,None,:]],axis=1)):
        value,h = direction(x)
        def loss(y):
            return (np.abs(y).sum(0)**2).sum()/4
        print(k,value,min((loss(x@expm(h*t))-loss(x),t) for t in np.logspace(-10,-2,50)),flush=True)
