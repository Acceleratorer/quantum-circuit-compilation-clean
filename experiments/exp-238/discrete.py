"""Monotone discrete angle edits preserving the incumbent code bits."""
import io
import json
from pathlib import Path
import sys
import zipfile
import numpy as np
from scipy.linalg import block_diag

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'exp-236'))
from train import initialize
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'exp-217'))
from scan import change


def greedy(words,leaves,x,residual,weights,decode,candidates):
    accepted = 0
    touched = set()
    predicted = float(np.linalg.norm(residual)**2)
    for _,row,col,sign in sorted(candidates):
        if (row,col) in touched:
            continue
        value = (int(words[row,col])+4*sign)%128
        if value>>5 != int(words[row,col])>>5:
            continue
        trial = words[row:row+1].copy()
        trial[0,col] = value
        proposed = decode(trial)[0]
        d = proposed-leaves[row]
        block = row//127
        w = weights[block,row%127]
        y = w@x[block]
        a = w@w
        rd = residual@d
        delta = float(change(d@d,y@y,d@y,a,y@rd,d@rd))
        if delta>=-1e-15:
            continue
        residual -= np.outer(d,y)+np.outer(y,d)+a*np.outer(d,d)
        x[block] += w[:,None]*d
        words[row,col] = value
        leaves[row] = proposed
        predicted += delta
        accepted += 1
        touched.add((row,col))
    np.testing.assert_allclose(np.linalg.norm(residual)**2,predicted,atol=1e-11)
    return accepted


def run(archive,verifier_dir,previous,output,rounds=3):
    inputs,one_body,u,w,target,initial = initialize(archive,verifier_dir,previous)
    from scoreinfra.dfthc_math import reconstruct_u_vectors
    with zipfile.ZipFile(archive) as z:
        p = dict(np.load(io.BytesIO(z.read('dfthcsos/submission.npz'))))
    data = np.load(previous)
    all_words = data['angle_words'] if 'angle_words' in data.files else p['angle_words']
    words = all_words[76:].astype(int).copy()
    original = words.copy()
    edges = p['tree_edges']
    i,j = np.tril_indices(76)
    scale = np.where(i==j,1.,np.sqrt(2.))
    def decode(table):
        v = reconstruct_u_vectors(table/64,edges)
        return v[:,i]*v[:,j]*scale
    leaves = decode(words)
    x = w.transpose(0,2,1)@leaves.reshape(9,127,-1)
    flat = x.reshape(-1,len(i))
    residual = target-flat.T@flat
    np.testing.assert_allclose(np.linalg.norm(residual),initial,atol=1e-9)
    weights = block_diag(*w)
    a = (weights*weights).sum(1)
    report = dict(initial_error=initial,step=4,preserved_bits=[0,1,5,6],rounds=[])
    destination = Path(output)
    for sweep in range(1,int(rounds)+1):
        flat = x.reshape(-1,len(i))
        y = weights@flat
        ry = y@residual
        norm = float(np.linalg.norm(residual))
        y2 = (y*y).sum(1)
        candidates = []
        exact = 0
        for col in range(75):
            for sign in (-1,1):
                trial = words.copy()
                values = (words[:,col]+4*sign)%128
                valid = values>>5==words[:,col]>>5
                trial[:,col] = values
                d = decode(trial)-leaves
                d2 = (d*d).sum(1)
                base = change(d2,y2,(d*y).sum(1),a,(d*ry).sum(1),0)
                ids = np.flatnonzero(valid & (d2>1e-24) & (base-2*a*norm*d2 < -1e-15))
                exact += len(ids)
                if len(ids):
                    values = base[ids]-2*a[ids]*((d[ids]@residual)*d[ids]).sum(1)
                    candidates.extend((float(v),int(row),col,sign) for row,v in zip(ids,values) if v < -1e-15)
        accepted = greedy(words,leaves,x,residual,w,decode,candidates)
        direct = target-x.reshape(-1,len(i)).T@x.reshape(-1,len(i))
        np.testing.assert_allclose(residual,direct,atol=1e-10)
        error = float(np.linalg.norm(direct))
        assert error<=norm+1e-10
        assert not np.any((words^original)&0x63)
        row = dict(sweep=sweep,screened_exact=exact,candidates=len(candidates),accepted=accepted,error=error,
                   changed_entries=int((words!=original).sum()))
        report['rounds'].append(row)
        print(json.dumps(row),flush=True)
        full = np.concatenate([all_words[:76],words])
        np.savez(destination,angle_words=full,W=w,error_2=error)
        Path(str(destination)+'.json').write_text(json.dumps(report,indent=2))
        if not accepted:
            break
    return report


if __name__=='__main__':
    run(*sys.argv[1:5],rounds=int(sys.argv[5]) if len(sys.argv)>5 else 3)
