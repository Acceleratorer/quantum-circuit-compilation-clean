"""Matched fixed-W grid arms on the frozen completed exp-286 checkpoint."""
from pathlib import Path
import hashlib
import json
import sys
import time
import numpy as np
from adaptive import adaptive_selector

sys.path.insert(0,str(Path(__file__).parents[1]/'exp-282'))
from grid import optimize,packed_rows,factors,BASELINE_SHA

SOURCE_SHA='46b26fea566fea5f6f29c550bcdb6fc6cbe921e879c800d1c82b24df553cf0d7'
TARGET_SHA='ebf93a164b67d5e2aed426c0302c9cedb0a7ccb785c394e71d2cf0653ab9814e'


def run():
    root=Path('tmp/exp288');root.mkdir(parents=True,exist_ok=True)
    assert not (root/'summary.json').exists(),'Fresh run only'
    started=time.perf_counter();source=Path('tmp/exp286/best_body.npz');baseline=Path('tmp/exp258/inputs/submission.npz')
    assert hashlib.sha256(source.read_bytes()).hexdigest()==SOURCE_SHA
    assert hashlib.sha256(baseline.read_bytes()).hexdigest()==BASELINE_SHA
    p=dict(np.load(source));parent=dict(np.load(baseline))
    sys.path.insert(0,'tmp/competition_data_refresh/verifiers/dfthcsos')
    import verify
    from scoreinfra.dfthc_math import reconstruct_u_vectors as decode
    inputs=verify.load_inputs(parent)
    np.testing.assert_array_equal(p['tree_edges'],parent['tree_edges'])
    np.testing.assert_array_equal(p['U'],decode(p['angle_words']/64,p['tree_edges']).reshape(p['U'].shape))
    i,j=np.tril_indices(76);scale=np.where(i==j,1.,np.sqrt(2.))
    target=inputs.ref['tei'][i[:,None],j[:,None],i,j]*scale[:,None]*scale
    shift=np.outer(inputs.S[i,j]*scale,i==j);target+=(shift+shift.T)/2
    assert hashlib.sha256(target.astype('<f8').tobytes()).hexdigest()==TARGET_SHA
    helper_paths=[Path(sys.modules['grid'].__file__),Path(sys.modules['ranking'].__file__),Path(__file__).with_name('adaptive.py')]
    hashes={str(path):hashlib.sha256(path.read_bytes()).hexdigest() for path in helper_paths}
    x=factors(packed_rows(decode(p['angle_words']/64,p['tree_edges'])),p['W'])
    flat=x.transpose(1,0,2).reshape(2926,-1);initial=float(np.linalg.norm(flat@flat.T-target))
    assert abs(initial-.16024443474151925)<2e-10
    report=dict(source_body_sha256=SOURCE_SHA,fixed_baseline_sha256=BASELINE_SHA,target_sha256=TARGET_SHA,
                helper_hashes=hashes,initial_error2_Ha=initial,seed=288,max_accepted_moves=20,
                per_arm_coordinate_seconds_cap=90,adaptive_batch=32,guard=1e-11,W_fixed=True,
                setup_seconds=time.perf_counter()-started,arms=[],status='running')
    (root/'summary.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(dict(event='initial_verified',error2_Ha=initial)),flush=True)
    for name,callback in [('baseline_linear128',None),('adaptive_batch32',adaptive_selector)]:
        tick=time.perf_counter()
        words,vectors,row=optimize(p['angle_words'],p['W'],p['tree_edges'],target,decode,
                                  max_steps=20,seconds=90,seed=288,selection_callback=callback)
        wall=time.perf_counter()-tick
        candidate=dict(p);candidate.update(angle_words=words,U=vectors.reshape(p['U'].shape))
        np.testing.assert_array_equal(candidate['W'],p['W'])
        # Independent direct all-row decode and tensor norm beyond helper's own checks.
        decoded=decode(words/64,p['tree_edges']);np.testing.assert_array_equal(candidate['U'],decoded.reshape(p['U'].shape))
        xx=factors(packed_rows(decoded),candidate['W']);ff=xx.transpose(1,0,2).reshape(2926,-1)
        direct=float(np.linalg.norm(ff@ff.T-target))
        np.testing.assert_allclose(direct,row['final_direct_error2_Ha'],atol=2e-10,rtol=2e-9)
        path=root/f'{name}.npz';np.savez(path,**candidate)
        row.update(name=name,arm_wall_seconds=wall,independent_direct_error2_Ha=direct,
                   total_exact_queries=sum(r['exact_scored'] for r in row['rounds']),
                   exact_queries_per_round=[r['exact_scored'] for r in row['rounds']],
                   body_npz_sha256=hashlib.sha256(path.read_bytes()).hexdigest())
        report['arms'].append(row)
        assert hashlib.sha256(source.read_bytes()).hexdigest()==SOURCE_SHA
        for helper,digest in hashes.items():assert hashlib.sha256(Path(helper).read_bytes()).hexdigest()==digest
        (root/'summary.json').write_text(json.dumps(report,indent=2)+'\n')
        print(json.dumps({k:v for k,v in row.items() if k not in {'steps','rounds'}}),flush=True)
    a,b=report['arms'];prefix=0
    for left,right in zip(a['steps'],b['steps']):
        if any(left[k]!=right[k] for k in ('body_row','angle_column','direction')):break
        prefix+=1
    report.update(status='complete',source_unchanged=True,matching_initial_move_prefix=prefix,
                  final_error_difference_adaptive_minus_baseline_Ha=b['final_direct_error2_Ha']-a['final_direct_error2_Ha'],
                  elapsed_seconds=time.perf_counter()-started,
                  scope='One ordered matched-seed comparison; adaptive certificate covers sampled1024 only, trajectories may diverge',
                  full_metrics_run=False,compiler_run=False,native_run=False)
    (root/'summary.json').write_text(json.dumps(report,indent=2)+'\n')


if __name__=='__main__':run()
