"""Choose shared leaf supports for spectral factors by simultaneous pursuit."""
from pathlib import Path
import sys
import numpy as np
import json

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'exp-228'))
from regroup import fit


def pursue(pool,target,count,usage=None,penalty=0.):
    gram = pool.T@pool
    norms = np.diag(gram).copy()
    correlation = pool.T@target
    projected = np.empty((len(norms),0))
    selected = []
    captured = 0.
    if usage is None:
        usage = np.zeros(len(norms))
    for _ in range(count):
        scores = (correlation*correlation).sum(1)/np.maximum(norms,1e-25)
        scores /= 1+penalty*usage
        scores[norms<1e-20] = -np.inf
        scores[selected] = -np.inf
        a = int(np.argmax(scores))
        assert np.isfinite(scores[a])
        scale = np.sqrt(norms[a])
        v = (gram[:,a]-projected@projected[a])/scale
        alpha = correlation[a]/scale
        captured += alpha@alpha
        correlation -= v[:,None]*alpha
        norms = np.maximum(norms-v*v,0.)
        projected = np.column_stack([projected,v])
        selected.append(a)
    assert captured <= np.linalg.norm(target)**2+1e-8
    return np.array(selected),float(max(0,np.linalg.norm(target)**2-captured))


def choose(coords,reduced,output):
    d,u = np.linalg.eigh(reduced)
    order = np.argsort(d)[-418:][::-1]
    factor = u[:,order]*np.sqrt(np.maximum(d[order],0))
    groups = []
    usage = np.zeros(coords.shape[1],dtype=int)
    residues = []
    for k in range(22):
        selected,residual = pursue(coords,factor[:,k::22],63,usage,0.02)
        usage[selected] += 1
        groups.append(selected)
        residues.append(residual)
    Path(output+'.selection.json').write_text(json.dumps(dict(
        residual_factor_norm_squared=residues,distinct=int(sum(usage>0)),
        mixed_groups=[len(set((g//127).tolist())) for g in groups]),indent=2))
    return groups


if __name__=='__main__':
    fit(*sys.argv[1:4],groups_override=lambda a,b:choose(a,b,sys.argv[3]))
