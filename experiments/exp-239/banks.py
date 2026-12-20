"""Flip angle bit planes on full address banks while preserving mixed cells."""
import io
import json
from pathlib import Path
import sys
import zipfile
import numpy as np
from scipy.linalg import block_diag

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'exp-236'))
from train import initialize


def terms(d,y,h,gy=None):
    gd = d@d.T
    gy = y@y.T if gy is None else gy
    c = d@y.T
    quad = float(np.trace(h@gd@h@gd))
    norm = float(2*np.sum(gd*gy)+2*np.trace(c@c)+4*np.trace(c@gd@h)+quad)
    return norm,max(0.,quad)


def exact(d,y,h,residual):
    norm,_ = terms(d,y,h)
    rd = d@residual
    return float(norm-4*np.sum(rd*y)-2*np.trace(h@(rd@d.T)))


def cells(words):
    n,rem = divmod(len(words),16)
    x = words[:16*n].reshape(n,16,-1)
    full = x^x[:,:1]^x[:1]^x[:1,:1]
    partial = words[16*n+1:]^words[16*n]^words[1:rem]^words[0] if rem>1 else np.empty((0,words.shape[1]),dtype=int)
    return full,partial


def run(archive,verifier_dir,previous,output,rounds=2,bits=(0,1,2)):
    _,_,u,w,target,initial = initialize(archive,verifier_dir,previous)
    from scoreinfra.dfthc_math import reconstruct_u_vectors
    with zipfile.ZipFile(archive) as z:
        p = dict(np.load(io.BytesIO(z.read('dfthcsos/submission.npz'))))
    previous_data = np.load(previous)
    all_words = previous_data['angle_words'] if 'angle_words' in previous_data.files else p['angle_words']
    original = all_words.astype(int).copy()
    body = original[76:].copy()
    edges = p['tree_edges']
    i,j = np.tril_indices(76)
    scale = np.where(i==j,1.,np.sqrt(2.))
    def decode(words):
        v = reconstruct_u_vectors(words/64,edges)
        return v[:,i]*v[:,j]*scale
    leaves = decode(body)
    weights = block_diag(*w)
    x = weights.T@leaves
    residual = target-x.T@x
    np.testing.assert_allclose(np.linalg.norm(residual),initial,atol=1e-9)
    report = dict(initial_error=initial,bits=list(bits),bank_size=16,rounds=[])
    for sweep in range(1,int(rounds)+1):
        y_all = weights@x
        ry_all = y_all@residual
        norm = float(np.linalg.norm(residual))
        candidates = []
        tested = 0
        attempted = 0
        no_effect = 0
        for bank in range(5,77):
            ids = np.arange(16*bank,min(16*bank+16,1219))-76
            y = y_all[ids]
            ry = ry_all[ids]
            h = weights[ids]@weights[ids].T
            gy = y@y.T
            for col in range(75):
                for bit in bits:
                    attempted += 1
                    trial = body[ids].copy()
                    trial[:,col] ^= 1<<bit
                    d = decode(trial)-leaves[ids]
                    if np.linalg.norm(d)<1e-12:
                        no_effect += 1
                        continue
                    norm2,quad2 = terms(d,y,h,gy)
                    lower = norm2-4*np.sum(d*ry)-2*norm*np.sqrt(quad2)
                    if lower>=-1e-15: continue
                    tested += 1
                    value = exact(d,y,h,residual)
                    if value < -1e-15:
                        candidates.append((value,bank,col,bit))
            if bank%12==4:
                print('screen',sweep,bank,'exact',tested,'candidates',len(candidates),flush=True)
        accepted = []
        for _,bank,col,bit in sorted(candidates):
            ids = np.arange(16*bank,min(16*bank+16,1219))-76
            trial = body[ids].copy()
            trial[:,col] ^= 1<<bit
            proposed = decode(trial)
            d = proposed-leaves[ids]
            v = weights[ids].T
            y = v.T@x
            h = v.T@v
            value = exact(d,y,h,residual)
            if value>=-1e-15: continue
            residual -= d.T@y+y.T@d+d.T@h@d
            x += v@d
            body[ids] = trial
            leaves[ids] = proposed
            accepted.append([bank,col,bit,value])
        full_words = np.concatenate([all_words[:76],body])
        for a,b in zip(cells(full_words),cells(original)):
            np.testing.assert_array_equal(a,b)
        direct = target-x.T@x
        np.testing.assert_allclose(residual,direct,atol=1e-10)
        error = float(np.linalg.norm(direct))
        assert error<=norm+1e-10
        row = dict(sweep=sweep,exact=tested,candidates=len(candidates),accepted=accepted,
                   attempted=attempted,no_effect=no_effect,
                   error=error,changed_entries=int((full_words!=original).sum()))
        report['rounds'].append(row)
        print(json.dumps({k:v if k!='accepted' else len(v) for k,v in row.items()}),flush=True)
        np.savez(output,angle_words=full_words,W=w,error_2=error)
        Path(output+'.json').write_text(json.dumps(report,indent=2))
        if not accepted: break


if __name__=='__main__':
    run(*sys.argv[1:5],rounds=int(sys.argv[5]) if len(sys.argv)>5 else 2,
        bits=tuple(map(int,sys.argv[6].split(','))) if len(sys.argv)>6 else (0,1,2))
