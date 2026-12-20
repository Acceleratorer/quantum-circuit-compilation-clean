"""Minimize the chemistry L1 cost along orthogonal column rotations."""
import io
import sys
import zipfile
import numpy as np


def best_pair(x):
    a, b = np.triu_indices(x.shape[1], 1)
    u, v = x[:, a].T, x[:, b].T
    # Sweep the first quadrant. Each coordinate crosses one axis.
    t = np.arctan2(v, u) % (np.pi/2)
    order = np.argsort(t, axis=1)
    t = np.take_along_axis(t, order, axis=1)
    def cumulative(y):
        return np.cumsum(np.take_along_axis(y, order, axis=1), axis=1)
    su, sv = np.sign(u), np.sign(v)
    # At exactly zero, start on the negative side of the crossing.
    su = np.where(u == 0, -sv, su)
    sv = np.where(v == 0, su, sv)
    def coefficients(s):
        flip = np.where(s, su, 0)
        return [(su*y).sum(1)[:,None] - 2*cumulative(flip*y) for y in (u,v)]
    p,q = coefficients(su*sv < 0)
    su,sv = sv,su
    r,s = coefficients(su*sv > 0)
    c,h = np.cos(t), np.sin(t)
    initial = np.abs(u).sum(1)**2 + np.abs(v).sum(1)**2
    delta = (p*c+q*h)**2 + (s*c-r*h)**2 - initial[:,None]
    i,j = np.unravel_index(delta.argmin(), delta.shape)
    return float(delta[i,j]), [int(a[i]),int(b[i])], float(t[i,j])


def optimize(params):
    x = np.concatenate([params["W"],params["H2_I"][:,None,:]],axis=1)
    for k, block in enumerate(x):
        orig = block.copy()
        for step in range(100):
            gain, pair, t = best_pair(block)
            if gain >= -1e-11:
                break
            c,s = np.cos(t),np.sin(t)
            old = block[:,pair]
            new = old @ [[c,-s],[s,c]]
            assert abs((np.abs(new).sum(0)**2 - np.abs(old).sum(0)**2).sum()-gain)<1e-9
            block[:,pair] = new
        print(k,step,gain,((np.abs(block).sum(0)**2-np.abs(orig).sum(0)**2).sum()/4),flush=True)
        np.testing.assert_allclose(orig @ orig.T, block @ block.T, atol=1e-12)
    return dict(params,W=x[:,:-1],H2_I=x[:,-1])


if __name__ == "__main__":
    with zipfile.ZipFile(sys.argv[1]) as z:
        params = dict(np.load(io.BytesIO(z.read("dfthcsos/submission.npz"))))
    updated = optimize(params)
    sys.path.insert(0,sys.argv[2])
    import verify
    for p in (params,updated):
        print(verify.evaluate_words(verify.load_inputs(p),p["angle_words"],p["tree_edges"],7))
