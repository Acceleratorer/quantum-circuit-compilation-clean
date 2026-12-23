"""Screen changes to decoded chemistry leaves at fixed exp-216 weights."""
import io
import json
import sys
import zipfile
import numpy as np
from scipy.linalg import block_diag


def change(d2, y2, dy, a, dry, drd):
    # R = target - current. New approximation adds d y' + y d' + a d d'.
    return 2*d2*y2 + 2*dy**2 + 4*a*d2*dy + (a*d2)**2 - 4*dry - 2*a*drd


def run(archive, verifier_dir, path, output=None):
    sys.path.insert(0, verifier_dir)
    import verify
    from scoreinfra.dfthc_math import reconstruct_u_vectors
    with zipfile.ZipFile(archive) as z:
        p = dict(np.load(io.BytesIO(z.read("dfthcsos/submission.npz"))))
    inp = verify.load_inputs(p)
    data = np.load(path)
    w = block_diag(*data["W"])
    words = p["angle_words"][76:].astype(int)
    edges = p["tree_edges"]
    i,j = np.tril_indices(76)
    scale = np.where(i == j, 1., np.sqrt(2.))

    def decode(table):
        v = reconstruct_u_vectors(table/64, edges)
        return v[:,i]*v[:,j]*scale

    l = decode(words)
    target = inp.ref["tei"][i[:,None],j[:,None],i,j]*scale[:,None]*scale
    shift = np.outer(inp.S[i,j]*scale, i==j)
    target += (shift+shift.T)/2
    x = w.T @ l
    r = target - x.T @ x
    err = np.linalg.norm(r)
    assert abs(err-data["error_2"]) < 1e-9
    y = w @ x
    h = w @ w.T
    ry = y @ r
    def dist(g):
        return g.diagonal()[:,None]+g.diagonal()-g-g.T
    a,b = np.triu_indices(len(l),1)
    keep = a//127 != b//127
    a,b = a[keep],b[keep]
    delta = change(dist(l@l.T),dist(y@y.T),-dist(l@y.T),dist(h),
                   -dist(l@ry.T),dist(l@r@l.T))[a,b]
    k = np.argmin(delta)
    temp = l.copy()
    temp[[a[k],b[k]]] = temp[[b[k],a[k]]]
    new = w.T @ temp
    assert abs(np.linalg.norm(target-new.T@new)**2-err**2-delta[k]) < 1e-12
    result = dict(error=float(err),swaps=len(a), improving_swaps=int(sum(delta < -1e-15)),
                  best_swap=[int(a[k]),int(b[k])],swap_delta=float(delta[k]))
    print(json.dumps(result),flush=True)
    # Bound d' R d by the Frobenius norm, evaluate survivors exactly.
    count = exact = 0
    wins = []
    y2 = (y*y).sum(1)
    for col in range(words.shape[1]):
        for sign in (-1,1):
            trial = words.copy()
            trial[:,col] = (trial[:,col]+sign)%128
            d = decode(trial)-l
            d2 = (d*d).sum(1)
            base = change(d2,y2,(d*y).sum(1),h.diagonal(),(d*ry).sum(1),0)
            ids = np.flatnonzero((base-2*h.diagonal()*err*d2 < -1e-15) & (d2>1e-24))
            count += int(sum(d2>1e-24))
            exact += len(ids)
            if len(ids):
                drd = ((d[ids]@r)*d[ids]).sum(1)
                value = base[ids]-2*h.diagonal()[ids]*drd
                wins.extend((float(v),int(q),col,sign) for q,v in zip(ids,value) if v < -1e-15)
    result.update(changed=count,exact=exact,improving_angles=len(wins),
                  best_angles=sorted(wins)[:5],sum_negative=sum(v[0] for v in wins))
    if wins:
        delta,row,col,sign = min(wins)
        temp = words.copy()
        temp[row,col] = (temp[row,col]+sign)%128
        new = w.T @ decode(temp)
        assert abs(np.linalg.norm(target-new.T@new)**2-err**2-delta) < 1e-12
        result["batches"] = {}
        best = err
        for limit in (1, 3, 10, 75):
            temp = words.copy()
            used = np.zeros(len(words),dtype=int)
            for _,row,col,sign in sorted(wins):
                if used[row] < limit and temp[row,col] == words[row,col]:
                    temp[row,col] = (temp[row,col]+sign)%128
                    used[row] += 1
            new = w.T @ decode(temp)
            actual = float(np.linalg.norm(target-new.T@new))
            result["batches"][limit] = dict(edits=int(used.sum()),error=actual)
            if actual < best:
                best = actual
                if output:
                    full = p["angle_words"].copy()
                    full[76:] = temp
                    np.savez(output, angle_words=full, error_2=actual, W=data["W"])
    return result


if __name__ == "__main__":
    print(json.dumps(run(*sys.argv[1:]),indent=2))
