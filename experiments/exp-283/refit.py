"""Bounded W-only L-BFGS-B refit on the NEW exp-282 integer angle grid."""
from pathlib import Path
import hashlib
import json
import sys
import time
import numpy as np
from scipy.optimize import minimize

sys.path.insert(0,str(Path(__file__).parents[1]/'exp-236'))
from continuous import Model
sys.path.insert(0,str(Path(__file__).parents[1]/'exp-282'))
from grid import factors,packed_rows,BASELINE_SHA

SOURCE_SHA='13e07e10a3aa6376a1352546103ee4f368734e74c70a1145dc2fc707dbaa3110'
TARGET_SHA='ebf93a164b67d5e2aed426c0302c9cedb0a7ccb785c394e71d2cf0653ab9814e'


class WeightOnlyModel:
    """Only the W-coordinate suffix enters SciPy; the U prefix is immutable."""
    def __init__(self,target,u,w):
        self.model=Model(target,u.shape[-1],w.shape,float(np.sqrt(np.mean(w*w))))
        packed=self.model.pack(u,w)
        self.prefix=packed[:self.model.n_u].copy()
        self.initial=packed[self.model.n_u:].copy()
    def full(self,z):return np.concatenate([self.prefix,z])
    def evaluate(self,z):
        value,gradient=self.model.evaluate(self.full(z))
        return value,gradient[self.model.n_u:]
    def direct_error(self,z):return self.model.direct_error(self.full(z))
    def weights(self,z):return z.reshape(self.model.shape)*self.model.weight_scale


class TimeBudget(Exception):pass


def run():
    root=Path('tmp/exp283');assert not (root/'summary.json').exists();root.mkdir(parents=True,exist_ok=True)
    started=time.perf_counter()
    source=Path('tmp/exp282/best_body.npz');baseline_path=Path('tmp/exp258/inputs/submission.npz')
    assert hashlib.sha256(source.read_bytes()).hexdigest()==SOURCE_SHA
    assert hashlib.sha256(baseline_path.read_bytes()).hexdigest()==BASELINE_SHA
    p=dict(np.load(source));baseline=dict(np.load(baseline_path))
    words=p['angle_words'].copy();u=p['U'].copy();w=p['W'].copy()
    assert w.shape==(22,63,19) and words.shape==(1386,75)
    sys.path.insert(0,'tmp/competition_data_refresh/verifiers/dfthcsos')
    import verify
    from scoreinfra.dfthc_math import reconstruct_u_vectors
    inputs=verify.load_inputs(baseline)
    np.testing.assert_array_equal(p['tree_edges'],baseline['tree_edges'])
    decoded=reconstruct_u_vectors(words/64,p['tree_edges']).reshape(u.shape)
    np.testing.assert_array_equal(decoded,u)
    i,j=np.tril_indices(76);scale=np.where(i==j,1.,np.sqrt(2.))
    target=inputs.ref['tei'][i[:,None],j[:,None],i,j]*scale[:,None]*scale
    shift=np.outer(inputs.S[i,j]*scale,i==j);target+=(shift+shift.T)/2
    assert hashlib.sha256(target.astype('<f8').tobytes()).hexdigest()==TARGET_SHA
    fixed=WeightOnlyModel(target,u,w)
    initial=fixed.direct_error(fixed.initial)
    assert abs(initial-.3034965651599124)<2e-10,initial
    best=dict(z=fixed.initial.copy(),direct=initial,value=initial*initial/4)
    state=dict(evaluations=0,iterations=0,last_objective_seconds=1.,history=[],checkpoints=[])
    setup=time.perf_counter()-started;timer=time.perf_counter()
    print(json.dumps(dict(stage='initial_verified',error2_Ha=initial,weight_scale=fixed.model.weight_scale,
                          parameters=len(fixed.initial),setup_seconds=setup)),flush=True)
    checkpoint_direct=initial
    def checkpoint(reason):
        nonlocal checkpoint_direct
        direct=fixed.direct_error(best['z'])
        if direct<=checkpoint_direct:
            checkpoint_direct=direct
            candidate=dict(p);candidate['W']=fixed.weights(best['z'])
            np.testing.assert_array_equal(candidate['U'],u);np.testing.assert_array_equal(candidate['angle_words'],words)
            np.savez(root/'best_body.npz',**candidate)
            row=dict(iteration=state['iterations'],evaluation=state['evaluations'],direct_error2_Ha=direct,
                     elapsed_seconds=time.perf_counter()-timer,reason=reason)
            state['checkpoints'].append(row)
            (root/'checkpoint.json').write_text(json.dumps(row,indent=2)+'\n')
    checkpoint('initial')
    def objective(z):
        elapsed=time.perf_counter()-timer
        if elapsed>=90-max(3.,2*state['last_objective_seconds']):raise TimeBudget()
        before=time.perf_counter();value,gradient=fixed.evaluate(z)
        state['last_objective_seconds']=time.perf_counter()-before;state['evaluations']+=1
        if value<best['value']:best.update(z=z.copy(),value=value)
        return value,gradient
    def callback(z):
        state['iterations']+=1
        if state['iterations']%10==0:
            checkpoint('iteration')
            row=dict(iteration=state['iterations'],best_expanded_error2_Ha=float(np.sqrt(max(0,4*best['value']))),
                     checkpoint_direct_error2_Ha=checkpoint_direct,elapsed_seconds=time.perf_counter()-timer)
            state['history'].append(row);print(json.dumps(row),flush=True)
    result=None;reason='time_limit_guard'
    try:
        result=minimize(objective,fixed.initial,jac=True,method='L-BFGS-B',callback=callback,
                        options=dict(maxiter=100,maxcor=15,maxls=40,ftol=1e-14,gtol=1e-8))
        reason=str(result.message)
    except TimeBudget:pass
    optimization_seconds=time.perf_counter()-timer
    checkpoint('terminal')
    saved=dict(np.load(root/'best_body.npz'))
    np.testing.assert_array_equal(saved['angle_words'],words);np.testing.assert_array_equal(saved['U'],u)
    assert hashlib.sha256(source.read_bytes()).hexdigest()==SOURCE_SHA
    # Independent official redecoding and dense grouped-tensor reconstruction.
    vectors=reconstruct_u_vectors(saved['angle_words']/64,saved['tree_edges'])
    x=factors(packed_rows(vectors),saved['W']);flat=x.transpose(1,0,2).reshape(2926,-1)
    direct=float(np.linalg.norm(flat@flat.T-target))
    np.testing.assert_allclose(direct,checkpoint_direct,atol=2e-9,rtol=2e-8)
    report=dict(source_new_grid_npz_sha256=SOURCE_SHA,fixed_baseline_npz_sha256=BASELINE_SHA,
                fixed_target_pair_tensor_sha256=TARGET_SHA,
                output_npz_sha256=hashlib.sha256((root/'best_body.npz').read_bytes()).hexdigest(),
                gradient_model_sha256=hashlib.sha256(Path(sys.modules['continuous'].__file__).read_bytes()).hexdigest(),
                initial_error2_Ha=initial,final_direct_error2_Ha=direct,
                best_expanded_error2_Ha=float(np.sqrt(max(0,4*best['value']))),
                two_body_gate_pass=direct<=.02,words_fixed=True,U_fixed=True,source_unchanged=True,
                W_shape=list(w.shape),parameters=len(fixed.initial),weight_scale=fixed.model.weight_scale,
                iterations=state['iterations'],evaluations=state['evaluations'],reason=reason,
                optimizer_success=bool(result.success) if result is not None else False,
                iteration_limit=100,objective_budget_seconds=90,optimization_seconds=optimization_seconds,
                setup_seconds=setup,total_seconds=time.perf_counter()-started,
                checkpoints=state['checkpoints'],history=state['history'],
                scope='W-only continuous refit on NEW exp-282 integer words; no further grid moves',
                limitations='Two-body objective only; no one-body, lambda, score, compiler or native evaluation',
                full_metrics_run=False,compiler_run=False,native_run=False)
    report['still_improving_at_limit']=bool(len(state['checkpoints'])>=2 and
        state['checkpoints'][-1]['direct_error2_Ha']<state['checkpoints'][-2]['direct_error2_Ha']-1e-10)
    report['converged']=bool(result is not None and result.success)
    (root/'summary.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps({k:v for k,v in report.items() if k not in {'history','checkpoints'}},indent=2))


if __name__=='__main__':run()
