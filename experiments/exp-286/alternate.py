"""Bounded, checkpointed alternating Chemistry feasibility probe; no services/resume."""
from pathlib import Path
from datetime import datetime,timezone
import hashlib
import json
import os
import sys
import time
import numpy as np
from scipy.optimize import minimize

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'exp-282'))
from grid import optimize,packed_rows,factors,BASELINE_SHA
sys.path.insert(0,str(HERE.parent/'exp-283'))
from refit import WeightOnlyModel

SOURCE_SHA='0fe26d7b732efec46a07c5456931e7495833852886d3208ed4a9142a77d77d5e'
TARGET_SHA='ebf93a164b67d5e2aed426c0302c9cedb0a7ccb785c394e71d2cf0653ab9814e'
SETTINGS=dict(max_cycles=4,weight_max_iterations=200,weight_seconds=120,
              grid_max_moves=60,grid_seconds=90,global_seconds=900,
              initial_grid_seed=286,stagnation_Ha=1e-5,stagnant_cycles=2,
              checkpoint_weight_iterations=10,accuracy_gate_Ha=.02)


def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def atomic_json(path,value):
    temp=path.with_suffix('.pending.json');temp.write_text(json.dumps(value,indent=2)+'\n');temp.replace(path)


def atomic_body(path,body):
    temp=path.with_suffix('.pending.npz');np.savez(temp,**body);temp.replace(path)


def direct_body(body,target,decode):
    vectors=decode(body['angle_words']/64,body['tree_edges'])
    x=factors(packed_rows(vectors),body['W'])
    flat=x.transpose(1,0,2).reshape(len(target),-1)
    return float(np.linalg.norm(flat@flat.T-target))


class PhaseLimit(Exception):pass
class GateReached(Exception):pass


def weight_phase(body,target,decode,seconds,maxiter,checkpoint):
    started=time.perf_counter()
    fixed=WeightOnlyModel(target,body['U'],body['W'])
    original_words=body['angle_words'].copy();original_u=body['U'].copy()
    initial=direct_body(body,target,decode)
    best=dict(value=initial*initial/4,z=fixed.initial.copy(),error=initial,body=body)
    state=dict(iterations=0,evaluations=0,last_call_seconds=1.,checks=[])
    def save(reason):
        candidate=dict(body);candidate['W']=fixed.weights(best['z'])
        np.testing.assert_array_equal(candidate['angle_words'],original_words)
        np.testing.assert_array_equal(candidate['U'],original_u)
        error=direct_body(candidate,target,decode)
        if error<best['error']:
            best.update(error=error,body=candidate)
            row=dict(reason=reason,iterations=state['iterations'],evaluations=state['evaluations'],
                     direct_error2_Ha=error,phase_seconds=time.perf_counter()-started)
            state['checks'].append(row);checkpoint(candidate,error,row)
        if error<=SETTINGS['accuracy_gate_Ha']:raise GateReached()
    def objective(z):
        if time.perf_counter()-started>=seconds-max(4.,2*state['last_call_seconds']):raise PhaseLimit()
        tick=time.perf_counter();value,gradient=fixed.evaluate(z)
        state['last_call_seconds']=time.perf_counter()-tick;state['evaluations']+=1
        if value<best['value']:best.update(value=value,z=z.copy())
        return value,gradient
    def callback(z):
        state['iterations']+=1
        if state['iterations']%SETTINGS['checkpoint_weight_iterations']==0:save('iteration')
    result=None;reason='phase_time_guard'
    try:
        result=minimize(objective,fixed.initial,jac=True,method='L-BFGS-B',callback=callback,
                        options=dict(maxiter=maxiter,maxcor=15,maxls=40,ftol=1e-14,gtol=1e-8))
        reason=str(result.message)
    except PhaseLimit:pass
    except GateReached:reason='accuracy_gate'
    try:save('terminal')
    except GateReached:reason='accuracy_gate'
    final=direct_body(best['body'],target,decode)
    assert final<=initial+1e-12
    np.testing.assert_array_equal(best['body']['angle_words'],original_words)
    np.testing.assert_array_equal(best['body']['U'],original_u)
    return best['body'],dict(kind='weights',initial_error2_Ha=initial,final_direct_error2_Ha=final,
        iterations=state['iterations'],evaluations=state['evaluations'],reason=reason,
        phase_seconds=time.perf_counter()-started,checkpoints=state['checks'],
        weight_scale=fixed.model.weight_scale,converged=bool(result is not None and result.success))


def grid_phase(body,target,decode,seconds,max_moves,seed):
    started=time.perf_counter()
    words,vectors,record=optimize(body['angle_words'],body['W'],body['tree_edges'],target,decode,
                                max_steps=max_moves,seconds=seconds-4,seed=seed)
    candidate=dict(body);candidate.update(angle_words=words,U=vectors.reshape(body['U'].shape))
    np.testing.assert_array_equal(candidate['W'],body['W'])
    assert np.issubdtype(words.dtype,np.integer) and np.all((words>=0)&(words<128))
    direct=direct_body(candidate,target,decode)
    np.testing.assert_allclose(direct,record['final_direct_error2_Ha'],atol=2e-10,rtol=2e-9)
    assert direct<=record['initial_error2_Ha']+1e-12
    record.update(kind='grid',seed=seed,phase_seconds=time.perf_counter()-started)
    return candidate,record


def run():
    root=Path('tmp/exp286');root.mkdir(parents=True,exist_ok=True)
    assert not (root/'manifest.json').exists(),'Fresh run only; automatic restart/resume is disabled'
    source=Path('tmp/exp284/best_body.npz');baseline_path=Path('tmp/exp258/inputs/submission.npz')
    helpers={str(HERE.parent/'exp-282/grid.py'):sha(HERE.parent/'exp-282/grid.py'),
             str(HERE.parent/'exp-283/refit.py'):sha(HERE.parent/'exp-283/refit.py'),
             str(HERE.parent/'exp-236/continuous.py'):sha(HERE.parent/'exp-236/continuous.py')}
    assert sha(source)==SOURCE_SHA and sha(baseline_path)==BASELINE_SHA
    manifest=dict(pid=os.getpid(),start_utc=datetime.now(timezone.utc).isoformat(),status='setup',
                  source_body=str(source.resolve()),source_body_sha256=SOURCE_SHA,
                  baseline_npz_sha256=BASELINE_SHA,target_sha256=TARGET_SHA,settings=SETTINGS,
                  helpers=helpers,runner_sha256=sha(__file__),blas_threads=os.environ.get('OPENBLAS_NUM_THREADS'))
    atomic_json(root/'manifest.json',manifest)
    setup_started=time.perf_counter()
    body=dict(np.load(source));baseline=dict(np.load(baseline_path))
    assert body['W'].shape==(22,63,19) and body['angle_words'].shape==(1386,75)
    sys.path.insert(0,'tmp/competition_data_refresh/verifiers/dfthcsos')
    import verify
    from scoreinfra.dfthc_math import reconstruct_u_vectors as decode
    inputs=verify.load_inputs(baseline)
    np.testing.assert_array_equal(body['tree_edges'],baseline['tree_edges'])
    np.testing.assert_array_equal(body['U'],decode(body['angle_words']/64,body['tree_edges']).reshape(body['U'].shape))
    i,j=np.tril_indices(76);scale=np.where(i==j,1.,np.sqrt(2.))
    target=inputs.ref['tei'][i[:,None],j[:,None],i,j]*scale[:,None]*scale
    shift=np.outer(inputs.S[i,j]*scale,i==j);target+=(shift+shift.T)/2
    assert hashlib.sha256(target.astype('<f8').tobytes()).hexdigest()==TARGET_SHA
    initial=direct_body(body,target,decode);assert abs(initial-.18334422311893284)<2e-10
    setup_seconds=time.perf_counter()-setup_started;global_started=time.perf_counter()
    state=dict(body=body,error=initial,history=[],checkpoints=[],cycles=[],status='running')
    def check_sources():
        assert sha(source)==SOURCE_SHA
        for path,digest in helpers.items():assert sha(path)==digest,('helper changed',path)
    def persist():
        atomic_json(root/'history.json',dict(status=state['status'],initial_error2_Ha=initial,
            best_direct_error2_Ha=state['error'],setup_seconds=setup_seconds,
            global_seconds=time.perf_counter()-global_started,phases=state['history'],
            checkpoints=state['checkpoints'],cycles=state['cycles']))
    def accept(candidate,error,metadata):
        check_sources()
        if error<state['error']:
            state.update(body=candidate,error=error)
            atomic_body(root/'best_body.npz',candidate)
            row=dict(metadata,direct_error2_Ha=error,npz_sha256=sha(root/'best_body.npz'),
                     global_seconds=time.perf_counter()-global_started)
            state['checkpoints'].append(row)
            print(json.dumps(dict(event='checkpoint',**row)),flush=True)
        persist()
    atomic_body(root/'best_body.npz',body);persist()
    manifest.update(status='running',initial_direct_error2_Ha=initial,setup_seconds=setup_seconds)
    atomic_json(root/'manifest.json',manifest)
    reason='cycle_limit';stagnant=0
    try:
        for cycle in range(1,SETTINGS['max_cycles']+1):
            cycle_initial=state['error']
            for kind in ('weights','grid'):
                check_sources()
                remaining=SETTINGS['global_seconds']-(time.perf_counter()-global_started)
                if remaining<=16:raise PhaseLimit()
                manifest.update(current_cycle=cycle,current_phase=kind)
                atomic_json(root/'manifest.json',manifest)
                print(json.dumps(dict(event='phase_start',cycle=cycle,kind=kind,error2_Ha=state['error'])),flush=True)
                phase_input=state['body']
                if kind=='weights':
                    candidate,record=weight_phase(phase_input,target,decode,
                        min(SETTINGS['weight_seconds'],remaining-6),SETTINGS['weight_max_iterations'],
                        lambda b,e,m:accept(b,e,dict(m,cycle=cycle,kind=kind)))
                    np.testing.assert_array_equal(candidate['angle_words'],phase_input['angle_words'])
                    np.testing.assert_array_equal(candidate['U'],phase_input['U'])
                else:
                    candidate,record=grid_phase(phase_input,target,decode,
                        min(SETTINGS['grid_seconds'],remaining-6),SETTINGS['grid_max_moves'],
                        SETTINGS['initial_grid_seed']+cycle-1)
                    np.testing.assert_array_equal(candidate['W'],phase_input['W'])
                actual=direct_body(candidate,target,decode)
                np.testing.assert_allclose(actual,record['final_direct_error2_Ha'],atol=2e-9,rtol=2e-8)
                accept(candidate,actual,dict(cycle=cycle,kind=kind,reason='phase_end'))
                record.update(cycle=cycle,best_checkpoint_error2_Ha=state['error'],output_sha256=sha(root/'best_body.npz'))
                state['history'].append(record);persist()
                print(json.dumps(dict(event='phase_end',cycle=cycle,kind=kind,error2_Ha=state['error'],
                                      seconds=record['phase_seconds'])),flush=True)
                if state['error']<=SETTINGS['accuracy_gate_Ha']:raise GateReached()
            improvement=cycle_initial-state['error']
            stagnant=stagnant+1 if improvement<SETTINGS['stagnation_Ha'] else 0
            state['cycles'].append(dict(cycle=cycle,initial_error2_Ha=cycle_initial,
                final_error2_Ha=state['error'],improvement_Ha=improvement,consecutive_stagnant=stagnant))
            persist()
            if stagnant>=SETTINGS['stagnant_cycles']:reason='two_stagnant_complete_cycles';break
    except PhaseLimit:reason='global_time_guard'
    except GateReached:reason='accuracy_gate'
    except Exception as exc:
        state['status']='failed';persist();manifest.update(status='failed',exception=repr(exc));atomic_json(root/'manifest.json',manifest)
        raise
    final=direct_body(state['body'],target,decode)
    np.testing.assert_allclose(final,state['error'],atol=2e-9,rtol=2e-8);check_sources()
    state['status']='complete';persist()
    manifest.update(status='complete',reason=reason,final_direct_error2_Ha=final,
        best_body_sha256=sha(root/'best_body.npz'),completed_cycles=len(state['cycles']),
        completed_phases=len(state['history']),global_seconds=time.perf_counter()-global_started,
        gate_pass=final<=.02,scope='H2 feasibility only; no offsets, one-body, lambda, score, compile or native run')
    atomic_json(root/'manifest.json',manifest)
    atomic_json(root/'summary.json',dict(manifest,phases=state['history'],cycles=state['cycles']))
    print(json.dumps(manifest),flush=True)


if __name__=='__main__':run()
