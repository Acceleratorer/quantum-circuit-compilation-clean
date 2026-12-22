"""Checkpointed exact Chemistry grid phase with W fixed at exp-283."""
from pathlib import Path
import hashlib
import json
import sys
import time
import numpy as np

sys.path.insert(0,str(Path(__file__).parents[1]/'exp-282'))
from grid import optimize,packed_rows,factors,BASELINE_SHA

SOURCE_SHA='60e7f97c365b2ce7ad636586282a73d1b15aefbc911f98a77a1cff04edf99749'
TARGET_SHA='ebf93a164b67d5e2aed426c0302c9cedb0a7ccb785c394e71d2cf0653ab9814e'


def direct_error(words,weights,edges,target,decode):
    vectors=decode(words/64,edges)
    x=factors(packed_rows(vectors),weights)
    flat=x.transpose(1,0,2).reshape(len(target),-1)
    return float(np.linalg.norm(flat@flat.T-target))


def run():
    root=Path('tmp/exp284');assert not (root/'summary.json').exists();root.mkdir(parents=True,exist_ok=True)
    started=time.perf_counter()
    source=Path('tmp/exp283/best_body.npz');baseline_path=Path('tmp/exp258/inputs/submission.npz')
    assert hashlib.sha256(source.read_bytes()).hexdigest()==SOURCE_SHA
    assert hashlib.sha256(baseline_path.read_bytes()).hexdigest()==BASELINE_SHA
    p=dict(np.load(source));baseline=dict(np.load(baseline_path))
    words=p['angle_words'].copy();weights=p['W'].copy();edges=p['tree_edges']
    assert words.shape==(1386,75) and weights.shape==(22,63,19)
    np.testing.assert_array_equal(edges,baseline['tree_edges'])
    sys.path.insert(0,'tmp/competition_data_refresh/verifiers/dfthcsos')
    import verify
    from scoreinfra.dfthc_math import reconstruct_u_vectors
    inputs=verify.load_inputs(baseline)
    i,j=np.tril_indices(76);scale=np.where(i==j,1.,np.sqrt(2.))
    target=inputs.ref['tei'][i[:,None],j[:,None],i,j]*scale[:,None]*scale
    shift=np.outer(inputs.S[i,j]*scale,i==j);target+=(shift+shift.T)/2
    assert hashlib.sha256(target.astype('<f8').tobytes()).hexdigest()==TARGET_SHA
    initial=direct_error(words,weights,edges,target,reconstruct_u_vectors)
    assert abs(initial-.19588442281727747)<2e-10,initial
    setup=time.perf_counter()-started
    report=dict(source_npz_sha256=SOURCE_SHA,fixed_baseline_npz_sha256=BASELINE_SHA,
                fixed_target_pair_tensor_sha256=TARGET_SHA,
                grid_helper_sha256=hashlib.sha256(Path(sys.modules['grid'].__file__).read_bytes()).hexdigest(),
                initial_error2_Ha=initial,checkpoint_error2_Ha=initial,chunks=[],accepted_steps=0,
                max_accepted_steps=150,grid_phase_wall_cap_seconds=180,chunk_max_steps=30,
                max_extra_seed_batches_after_no_improvement=2,W_fixed=True,setup_seconds=setup,status='running')
    (root/'best_body.npz').write_bytes(source.read_bytes())
    (root/'summary.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(dict(stage='initial_verified',error2_Ha=initial,setup_seconds=setup)),flush=True)
    phase_started=time.perf_counter();retries=0;attempt=0;reason='accepted_step_limit'
    while report['accepted_steps']<150:
        remaining=180-(time.perf_counter()-phase_started)
        if remaining<=14:reason='time_limit_guard';break
        seed=284+attempt;attempt+=1
        words_new,vectors,row=optimize(words,weights,edges,target,reconstruct_u_vectors,
                    max_steps=min(30,150-report['accepted_steps']),seconds=remaining-4,seed=seed)
        assert hashlib.sha256(source.read_bytes()).hexdigest()==SOURCE_SHA
        np.testing.assert_array_equal(weights,p['W'])
        assert np.issubdtype(words_new.dtype,np.integer) and np.all((words_new>=0)&(words_new<128))
        np.testing.assert_allclose(row['initial_error2_Ha'],report['checkpoint_error2_Ha'],atol=2e-10,rtol=2e-9)
        assert row['final_direct_error2_Ha']<=report['checkpoint_error2_Ha']+1e-12
        candidate=dict(p);candidate.update(angle_words=words_new,U=vectors.reshape(22,63,76))
        checkpoint=root/f'chunk_{attempt:02d}.npz';np.savez(checkpoint,**candidate)
        saved=dict(np.load(checkpoint))
        np.testing.assert_array_equal(saved['W'],p['W'])
        np.testing.assert_array_equal(saved['angle_words'],words_new)
        np.testing.assert_array_equal(saved['U'],reconstruct_u_vectors(words_new/64,edges).reshape(22,63,76))
        row.update(chunk=attempt,seed=seed,checkpoint_npz_sha256=hashlib.sha256(checkpoint.read_bytes()).hexdigest())
        report['chunks'].append(row);report['accepted_steps']+=row['accepted_steps']
        report['checkpoint_error2_Ha']=row['final_direct_error2_Ha']
        words=words_new
        (root/'best_body.npz').write_bytes(checkpoint.read_bytes())
        report['grid_phase_wall_seconds']=time.perf_counter()-phase_started
        (root/'summary.json').write_text(json.dumps(report,indent=2)+'\n')
        print(json.dumps(dict(stage='chunk_checkpoint',chunk=attempt,seed=seed,
                   cumulative_steps=report['accepted_steps'],error2_Ha=report['checkpoint_error2_Ha'],
                   phase_seconds=report['grid_phase_wall_seconds'])),flush=True)
        if row['stop_reason']=='time_limit_guard':reason='time_limit_guard';break
        if row['stop_reason']=='no_improvement_in_bounded_sample':
            if retries>=2:reason='no_improvement_after_bounded_seed_retries';break
            retries+=1
    phase_seconds=time.perf_counter()-phase_started
    final=direct_error(words,weights,edges,target,reconstruct_u_vectors)
    np.testing.assert_allclose(final,report['checkpoint_error2_Ha'],atol=2e-10,rtol=2e-9)
    assert hashlib.sha256(source.read_bytes()).hexdigest()==SOURCE_SHA
    saved=dict(np.load(root/'best_body.npz'));np.testing.assert_array_equal(saved['W'],p['W'])
    report.update(status='complete',reason=reason,final_direct_error2_Ha=final,
                  grid_phase_wall_seconds=phase_seconds,extra_seed_batches_used=retries,
                  summed_coordinate_loop_seconds=sum(c['optimization_seconds'] for c in report['chunks']),
                  output_body_npz_sha256=hashlib.sha256((root/'best_body.npz').read_bytes()).hexdigest(),
                  source_unchanged=True,two_body_gate_pass=final<=.02,
                  still_improving_at_limit=bool(report['chunks'] and report['chunks'][-1]['accepted_steps']>0 and
                     report['chunks'][-1]['stop_reason'] in {'time_limit_guard','accepted_step_limit'}),
                  converged=False,total_seconds=time.perf_counter()-started,
                  scope='Second exact integer-grid phase after exp-283 W refit; W fixed',
                  limitations='Bounded sampled proposals only; no global convergence, one-body, lambda or score claim',
                  W_refit_run=False,compiler_run=False,native_run=False,full_metrics_run=False)
    (root/'summary.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps({k:v for k,v in report.items() if k!='chunks'},indent=2))


if __name__=='__main__':run()
