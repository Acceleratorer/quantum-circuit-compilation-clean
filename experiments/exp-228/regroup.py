"""Fit regrouped Chemistry factors using subsets of the incumbent leaves."""
import io
import json
import sys
import zipfile
from pathlib import Path
import numpy as np


def fit(archive,verifier_dir,output,sweeps=100,strategy='overlap',groups_override=None,shape=(22,63,19)):
    assert strategy in ('overlap','coverage') and sweeps>0
    rank_r,bases,copies = shape
    assert 18<=rank_r<=27 and 1<=copies<=bases<=63
    sys.path.insert(0,verifier_dir)
    import verify
    from scoreinfra.dfthc_math import reconstruct_u_vectors
    with zipfile.ZipFile(archive) as z:
        p = dict(np.load(io.BytesIO(z.read('dfthcsos/submission.npz'))))
    inp = verify.load_inputs(p)
    vectors = reconstruct_u_vectors(p['angle_words']/64,p['tree_edges'])[76:]
    i,j = np.tril_indices(76)
    scale = np.where(i==j,1.,np.sqrt(2.))
    leaves = vectors[:,i]*vectors[:,j]*scale
    target = inp.ref['tei'][i[:,None],j[:,None],i,j]*scale[:,None]*scale
    shift = np.outer(inp.S[i,j]*scale,i==j)
    target += (shift+shift.T)/2
    root = np.linalg.qr(leaves.T,mode='reduced')[0]
    reduced = root.T@target@root
    outside = np.linalg.norm(target-root@reduced@root.T)**2
    coords = root.T@leaves.T
    w = p['W']
    # Allocate any third subgroups by the rank tail after two C-column fits.
    # Cluster columns by coefficient overlap.
    extra = rank_r-18
    priority = (np.argsort([np.linalg.norm(np.linalg.svd(coords[:,127*k:127*k+127]@w[k],compute_uv=False)[2*copies:])
                           for k in range(9)])[-extra:] if extra else np.array([],dtype=int))
    groups = []
    for k in range(9):
        n = 3 if k in priority else 2
        weights = w[k]
        importance = (weights*weights).sum(0)
        seeds = [int(np.argmax(importance))]
        normed = abs(weights)/np.maximum(np.linalg.norm(weights,axis=0),1e-30)
        while len(seeds)<n:
            scores = (1-(normed[:,seeds].T@normed).max(0))*importance
            seeds.append(int(np.argmax(scores)))
        centers = normed[:,seeds].copy()
        for _ in range(20):
            assignment = np.argmax(centers.T@normed,axis=0)
            for h in range(n):
                if (assignment==h).any():
                    center = (normed[:,assignment==h]*importance[assignment==h]).sum(1)
                    centers[:,h] = center/max(np.linalg.norm(center),1e-30)
        used = set()
        for h in range(n):
            score = (weights[:,assignment==h]**2).sum(1)
            if strategy=='coverage' and h==1:
                score[list(used)] = -np.inf
            selected = np.argsort(score)[-bases:]
            used.update(selected.tolist())
            groups.append(127*k+selected)
    if groups_override is not None:
        groups = groups_override(coords,reduced)
        priority = np.array([],dtype=int)
    assert len(groups)==rank_r
    blocks = np.array([np.linalg.qr(coords[:,g],mode='reduced')[0].T for g in groups])
    flat = blocks.reshape(rank_r*bases,-1)
    gram = (flat@flat.T).reshape(rank_r,bases,rank_r,bases).transpose(0,2,1,3).copy()
    rhs = blocks@reduced@blocks.transpose(0,2,1)
    b = np.zeros((rank_r,bases,bases))
    record = dict(shape=list(shape),source='exp-208',strategy=strategy,third_subgroups=priority.tolist(),
                  distinct_leaves=len(set(np.concatenate(groups).tolist())),sweeps={})
    print(json.dumps({k:v for k,v in record.items() if k!='sweeps'}),flush=True)
    for step in range(1,sweeps+1):
        for k in range(rank_r):
            local = rhs[k]-sum(gram[k]@b@gram[k].transpose(0,2,1))+b[k]
            d,u = np.linalg.eigh(local)
            x = u[:,-copies:]*np.sqrt(np.maximum(d[-copies:],0))
            b[k] = x@x.T
        if step==1 or step%10==0:
            delta = reduced-sum(blocks.transpose(0,2,1)@b@blocks)
            error = float(np.sqrt(outside+np.linalg.norm(delta)**2))
            record['sweeps'][step] = error
            print(step,error,flush=True)
    np.savez(output,groups=groups,covariances=b,blocks=blocks,error_2=error,columns=copies)
    Path(str(output)+'.json').write_text(json.dumps(record,indent=2))
    return record


if __name__=='__main__':
    fit(*sys.argv[1:4],strategy=sys.argv[4] if len(sys.argv)>4 else 'overlap',
        shape=tuple(map(int,sys.argv[5].split(','))) if len(sys.argv)>5 else (22,63,19))
