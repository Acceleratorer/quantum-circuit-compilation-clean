"""Exact Chemistry column splitting and an optimistic oracle-reuse cost screen."""
import hashlib
import io
import json
import math
from pathlib import Path
import sys
import zipfile

import numpy as np


def split(params,parts):
    r,b,c=params['W'].shape;n=params['U'].shape[-1]
    assert 1<=parts<=c
    width=(c+parts-1)//parts
    w=np.zeros((r*parts,b,width),dtype=params['W'].dtype)
    offset=np.zeros((r*parts,width),dtype=params['H2_I'].dtype)
    for group in range(r):
        for part in range(parts):
            start=part*width;stop=min(start+width,c)
            if stop<=start:continue
            w[group*parts+part,:,:stop-start]=params['W'][group,:,start:stop]
            offset[group*parts+part,:stop-start]=params['H2_I'][group,start:stop]
    body=params['angle_words'][n:].reshape(r,b,n-1)
    words=np.concatenate([params['angle_words'][:n],np.repeat(body,parts,axis=0).reshape(-1,n-1)])
    return dict(params,W=w,H2_I=offset,U=np.repeat(params['U'],parts,axis=0),angle_words=words)


def run(archive,verifier_dir,output):
    root=Path(output);assert not root.exists(),'Use a new output directory'
    root.mkdir(parents=True)
    with zipfile.ZipFile(archive) as z:
        raw=z.read('dfthcsos/submission.npz');p=dict(np.load(io.BytesIO(raw)))
    assert hashlib.sha256(raw).hexdigest()=='06e259ba9cfda30b26905149977e8ab8e0bf294247a00de488081d7c73e69e30'
    sys.path.insert(0,verifier_dir)
    import verify
    before=verify.evaluate_words(verify.load_inputs(p),p['angle_words'],p['tree_edges'],7)
    assert verify.passes_accuracy(before)
    baseline=before['lambda_eff']*12862*405
    report=dict(source_npz_sha256=hashlib.sha256(raw).hexdigest(),before=before,
                baseline_cost=baseline,baseline_loader=3220,variants=[])
    for parts in (2,3):
        candidate=split(p,parts)
        shape=candidate['W'].shape
        metrics=verify.evaluate_words(verify.load_inputs(candidate),candidate['angle_words'],candidate['tree_edges'],7)
        for key in ('error_1','error_2','Lambda','E_SOS','E_gap','lambda_eff'):
            np.testing.assert_allclose(before[key],metrics[key],atol=1e-9,rtol=1e-9)
        assert verify.passes_accuracy(metrics)
        h=verify.heuristic_costs(76,*shape,7);q=h['qubits']+35
        cost=metrics['lambda_eff']*(h['toffoli']+6440)*q
        max_loader=math.ceil((baseline/(metrics['lambda_eff']*q)-h['toffoli'])/2)-1
        row=dict(parts=parts,shape=list(shape),selection_bits=(len(candidate['angle_words'])-1).bit_length(),
                 metrics=metrics,total_qubits=q,heuristic_toffoli=h['toffoli'],
                 cost_if_original3220_oracle_could_be_reused_for_free=cost,
                 max_integer_loader_for_strict_improvement=max_loader,
                 oracle_wrapper_is_optimistic_not_implemented=True)
        report['variants'].append(row)
        print(json.dumps(row),flush=True)
    (root/'summary.json').write_text(json.dumps(report,indent=2)+'\n')
    return report


if __name__=='__main__':run(*sys.argv[1:])
