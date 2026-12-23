"""Chemistry column rotations using the official augmented weight norm."""
import io
import json
from pathlib import Path
import sys
import zipfile
import numpy as np

def augment(w,offset):
    """Stack native weights with w_B; offset is native, not NPZ H2_I."""
    return np.concatenate([w,(offset+w.sum(axis=1))[:,None,:]],axis=1)


def unpack(x):
    return x[:,:-1],x[:,-1]-x[:,:-1].sum(axis=1)


def norm(x):
    return float(np.sum(np.abs(x).sum(axis=-2)**2)/4)


def best_pair(x):
    # Direct evaluation avoids sign-event ambiguity at almost-zero crossings.
    a,b = np.triu_indices(x.shape[1],1)
    best = (0.,[int(a[0]),int(b[0])],0.)
    for start in range(0,len(a),16):
        ia,ib = a[start:start+16],b[start:start+16]
        u,v = x[:,ia].T,x[:,ib].T
        angles = np.concatenate([np.zeros((len(ia),1)),np.arctan2(v,u)%(np.pi/2)],axis=1)
        c,s = np.cos(angles)[...,None],np.sin(angles)[...,None]
        first = np.abs(c*u[:,None]+s*v[:,None]).sum(-1)
        second = np.abs(c*v[:,None]-s*u[:,None]).sum(-1)
        delta = first**2+second**2-(np.abs(u).sum(1)**2+np.abs(v).sum(1)**2)[:,None]
        i,j = np.unravel_index(delta.argmin(),delta.shape)
        if delta[i,j]<best[0]: best = (float(delta[i,j]),[int(ia[i]),int(ib[i])],float(angles[i,j]))
    return best


def optimize(x,maxsteps=100):
    x = x.copy()
    records = []
    for group,block in enumerate(x):
        start = block.copy()
        accepted = []
        for step in range(maxsteps):
            gain,pair,t = best_pair(block)
            if gain>=-1e-11: break
            c,s = np.cos(t),np.sin(t)
            old = block[:,pair].copy()
            new = old@np.array([[c,-s],[s,c]])
            np.testing.assert_allclose(norm(new)-norm(old),gain/4,atol=1e-10)
            block[:,pair] = new
            accepted.append(dict(pair=pair,angle=t,gain=gain/4))
        np.testing.assert_allclose(block@block.T,start@start.T,atol=1e-11,rtol=1e-11)
        row = dict(group=group,initial_norm=norm(start),final_norm=norm(block),
                   accepted=accepted,best_remaining_gain=gain/4)
        records.append(row)
        print(group,len(accepted),norm(block)-norm(start),flush=True)
    return x,records


def run(archive,verifier_dir,output):
    sys.path.insert(0,verifier_dir)
    import verify
    from scoreinfra.dfthc_math import lambda_h2
    with zipfile.ZipFile(archive) as z:
        p = dict(np.load(io.BytesIO(z.read('dfthcsos/submission.npz'))))
    original_w,native_offset,_,_ = verify.native_inputs(p)
    x = augment(original_w,native_offset)
    np.testing.assert_allclose(x[:,-1],p['H2_I'],atol=1e-14)
    # Preserve the stored coordinates exactly across a no-move search.
    x[:,-1] = p['H2_I']
    np.testing.assert_allclose(norm(x),lambda_h2(original_w,native_offset),atol=1e-11)
    rotated,records = optimize(x)
    w,offset = unpack(rotated)
    candidate = dict(p,W=w,H2_I=rotated[:,-1])
    before = verify.evaluate_words(verify.load_inputs(p),p['angle_words'],p['tree_edges'],7)
    unchanged = all(np.array_equal(candidate[k],v) for k,v in p.items())
    after = dict(before) if unchanged else verify.evaluate_words(
        verify.load_inputs(candidate),p['angle_words'],p['tree_edges'],7)
    for name in ('error_1','error_2','E_SOS','E_gap'):
        np.testing.assert_allclose(before[name],after[name],atol=1e-9,rtol=1e-9)
    root = Path(output)
    root.mkdir(parents=True,exist_ok=True)
    np.savez(root/'candidate.npz',**candidate)
    report = dict(before=before,after=after,initial_norm=norm(x),final_norm=norm(rotated),
                  identical_parameter_arrays=unchanged,after_metrics_reused=unchanged,
                  groups=records,accuracy_pass=bool(verify.passes_accuracy(after)),
                  changed_entries=int(np.count_nonzero(w!=p['W'])),
                  changed_augmented_entries=int(np.count_nonzero(rotated[:,-1]!=p['H2_I'])),
                  improves=bool(after['lambda_eff']<before['lambda_eff']))
    (root/'summary.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report),flush=True)


if __name__=='__main__': run(*sys.argv[1:])
