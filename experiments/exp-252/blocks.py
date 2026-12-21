"""Finite multi-column Chemistry rotations with bounded exact pair descent."""
import hashlib
import io
import json
from pathlib import Path
import sys
import time
import zipfile

import numpy as np
from certificate import sign_certificate

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'exp-243'))
from triples import descend,norm


def search(x,schedule=((4,20),(8,5)),restarts=2,steps=150,seed=252):
    assert restarts>0 and steps>0
    assert all(2<=width<=x.shape[-1] and trials>0 for width,trials in schedule)
    rng = np.random.default_rng(seed)
    x = x.copy()
    records = []
    for group,block in enumerate(x):
        original = block.copy()
        stages = []
        for width,trials in schedule:
            started = time.perf_counter()
            row = dict(width=width,trials=trials,attempts=0,accepted=[],best_local_delta=None)
            unique = set()
            for trial in range(trials):
                columns = sorted(rng.choice(block.shape[1],width,replace=False).tolist())
                unique.add(tuple(columns))
                current = block[:,columns].copy()
                current_norm = norm(current)
                best = current
                for _ in range(restarts):
                    q,r = np.linalg.qr(rng.normal(size=(width,width)))
                    q *= np.where(np.diag(r)<0,-1.,1.)
                    candidate = descend(current@q,maxsteps=steps)
                    np.testing.assert_allclose(candidate@candidate.T,current@current.T,atol=1e-10,rtol=1e-10)
                    delta = norm(candidate)-current_norm
                    row['attempts'] += 1
                    prior = row['best_local_delta']
                    row['best_local_delta'] = delta if prior is None else min(prior,delta)
                    if norm(candidate)<norm(best)-1e-11: best = candidate
                if norm(best)<current_norm-1e-11:
                    block[:,columns] = best
                    row['accepted'].append(dict(trial=trial,columns=columns,delta=norm(best)-current_norm))
            row.update(unique_blocks=len(unique),seconds=time.perf_counter()-started)
            stages.append(row)
            print(json.dumps(dict(group=group,**row)),flush=True)
        np.testing.assert_allclose(block@block.T,original@original.T,atol=1e-10,rtol=1e-10)
        records.append(dict(group=group,initial_norm=norm(original),final_norm=norm(block),stages=stages))
    return x,records


def run(archive,verifier_dir,output):
    root = Path(output)
    assert not root.exists(),'Use a new output directory'
    root.mkdir(parents=True)
    with zipfile.ZipFile(archive) as z:
        payload = z.read('dfthcsos/submission.npz')
        p = dict(np.load(io.BytesIO(payload)))
    assert p['W'].shape==(9,127,45)
    x = np.concatenate([p['W'],p['H2_I'][:,None,:]],axis=1)
    certificate = sign_certificate(x)
    if certificate['all_groups_attain_bound_exactly']:
        report = dict(status='skipped_exact_bound_attained',
                      source_npz_sha256=hashlib.sha256(payload).hexdigest(),certificate=certificate)
        (root/'summary.json').write_text(json.dumps(report,indent=2)+'\n')
        print(json.dumps(report),flush=True)
        return report
    updated,records = search(x)
    candidate = dict(p,W=updated[:,:-1],H2_I=updated[:,-1])
    unchanged = all(np.array_equal(candidate[k],v) for k,v in p.items())
    for key in set(p)-{'W','H2_I'}: np.testing.assert_array_equal(candidate[key],p[key])
    sys.path.insert(0,verifier_dir)
    import verify
    from scoreinfra.dfthc_math import lambda_h2
    w,offset,_,_ = verify.native_inputs(p)
    np.testing.assert_allclose(norm(x),lambda_h2(w,offset),atol=1e-11)
    before = verify.evaluate_words(verify.load_inputs(p),p['angle_words'],p['tree_edges'],7)
    after = dict(before) if unchanged else verify.evaluate_words(
        verify.load_inputs(candidate),p['angle_words'],p['tree_edges'],7)
    for key in ('error_1','error_2','E_SOS','E_gap'):
        np.testing.assert_allclose(after[key],before[key],atol=1e-9,rtol=1e-9)
    report = dict(source_npz_sha256=hashlib.sha256(payload).hexdigest(),seed=252,
                  schedule=[[4,20],[8,5]],restarts=2,descent_limit=150,
                  groups=records,initial_norm=norm(x),final_norm=norm(updated),
                  before=before,after=after,identical_parameter_arrays=unchanged,
                  after_metrics_reused=unchanged,accuracy_pass=bool(verify.passes_accuracy(after)),
                  improves=bool(after['lambda_eff']<before['lambda_eff']))
    np.savez(root/'candidate.npz',**candidate)
    (root/'summary.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps({k:v for k,v in report.items() if k!='groups'}),flush=True)


if __name__=='__main__': run(*sys.argv[1:])
