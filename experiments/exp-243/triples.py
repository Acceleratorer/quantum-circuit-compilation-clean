"""Seeded finite three-column Chemistry rotations followed by pair descent."""
import io
import json
from pathlib import Path
import sys
import time
import zipfile

import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'exp-242'))
from rotate import best_pair,norm


def descend(x,maxsteps=30):
    x = x.copy()
    initial = norm(x)
    for step in range(maxsteps):
        gain,pair,angle = best_pair(x)
        if gain>=-1e-11: break
        c,s = np.cos(angle),np.sin(angle)
        x[:,pair] = x[:,pair]@np.array([[c,-s],[s,c]])
    assert norm(x)<=initial+1e-10
    return x


def search(x,trials=100,restarts=2,seed=243):
    rng = np.random.default_rng(seed)
    x = x.copy()
    records = []
    for group,block in enumerate(x):
        original = block.copy()
        accepted = []
        best_delta = float('inf')
        attempts = 0
        visited = set()
        for trial in range(trials):
            columns = sorted(rng.choice(block.shape[1],3,replace=False).tolist())
            visited.add(tuple(columns))
            current = block[:,columns].copy()
            current_norm = norm(current)
            best = current
            for restart in range(restarts):
                q,r = np.linalg.qr(rng.normal(size=(3,3)))
                q *= np.where(np.diag(r)<0,-1.,1.)
                candidate = descend(current@q)
                delta = norm(candidate)-current_norm
                best_delta = min(best_delta,delta)
                attempts += 1
                np.testing.assert_allclose(candidate@candidate.T,current@current.T,atol=1e-11,rtol=1e-11)
                if norm(candidate)<norm(best)-1e-11: best = candidate
            if norm(best)<current_norm-1e-11:
                accepted.append(dict(trial=trial,columns=columns,delta=norm(best)-current_norm))
                block[:,columns] = best
        np.testing.assert_allclose(block@block.T,original@original.T,atol=1e-10,rtol=1e-10)
        record = dict(group=group,attempts=attempts,unique_triples=len(visited),
                      initial_norm=norm(original),final_norm=norm(block),
                      best_local_delta=best_delta,accepted=accepted)
        records.append(record)
        print(json.dumps(record),flush=True)
    return x,records


def run(archive,verifier_dir,output,trials=100):
    started = time.perf_counter()
    with zipfile.ZipFile(archive) as z:
        p = dict(np.load(io.BytesIO(z.read('dfthcsos/submission.npz'))))
    x = np.concatenate([p['W'],p['H2_I'][:,None,:]],axis=1)
    updated,records = search(x,trials=int(trials))
    candidate = dict(p,W=updated[:,:-1],H2_I=updated[:,-1])
    identical = all(np.array_equal(candidate[k],v) for k,v in p.items())
    sys.path.insert(0,verifier_dir)
    import verify
    from scoreinfra.dfthc_math import lambda_h2
    native_w,native_offset,_,_ = verify.native_inputs(p)
    np.testing.assert_allclose(norm(x),lambda_h2(native_w,native_offset),atol=1e-11)
    before = verify.evaluate_words(verify.load_inputs(p),p['angle_words'],p['tree_edges'],7)
    after = dict(before) if identical else verify.evaluate_words(
        verify.load_inputs(candidate),p['angle_words'],p['tree_edges'],7)
    for name in ('error_1','error_2','E_SOS','E_gap'):
        np.testing.assert_allclose(before[name],after[name],atol=1e-9,rtol=1e-9)
    report = dict(seed=243,trials_per_group=int(trials),restarts=2,descent_limit=30,
                  groups=records,initial_norm=norm(x),final_norm=norm(updated),
                  before=before,after=after,identical_parameter_arrays=identical,
                  after_metrics_reused=identical,accuracy_pass=bool(verify.passes_accuracy(after)),
                  improves=bool(after['lambda_eff']<before['lambda_eff']),seconds=time.perf_counter()-started)
    root = Path(output)
    root.mkdir(parents=True,exist_ok=True)
    np.savez(root/'candidate.npz',**candidate)
    (root/'summary.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report),flush=True)


if __name__=='__main__': run(*sys.argv[1:])
