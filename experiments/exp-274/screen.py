"""Bounded Chemistry grouping-aware initial-deletion screen and one LS projection."""
from pathlib import Path
import hashlib
import importlib.util
import io
import json
import sys
import time
import zipfile
import numpy as np
from scipy.linalg import solve_triangular
from scipy.optimize import linear_sum_assignment

sys.path.insert(0, 'tmp/github_publish/experiments/exp-268')
from assignment import assignment_costs, capacities, make_mapping
spec = importlib.util.spec_from_file_location('exp269_projection', 'tmp/github_publish/experiments/exp-269/warmstart.py')
projection = importlib.util.module_from_spec(spec)
spec.loader.exec_module(projection)


def increments(dictionary, weights, residual):
    q, r = np.linalg.qr(dictionary, mode='reduced')
    dual = solve_triangular(r.T, np.eye(len(r)), lower=True)
    norms = np.linalg.norm(dual, axis=0)
    v = q @ (dual / norms)
    a = weights.T / norms
    x = dictionary @ weights
    b = x @ a
    c = (a*a).sum(axis=0)
    gains = 2*(b*b).sum(axis=0)-c*c-4*(v*(residual@b)).sum(axis=0)+2*c*(v*(residual@v)).sum(axis=0)
    return gains, v, b, c


def check_formula():
    rng = np.random.default_rng(274)
    d = rng.normal(size=(17, 7)); w = rng.normal(size=(7, 4))
    x = d@w
    target = rng.normal(size=(17, 17)); target = (target+target.T)/2
    residual = x@x.T-target
    gain, v, b, c = increments(d, w, residual)
    for j in range(7):
        kept = np.delete(d,j,axis=1)
        fitted = kept @ np.linalg.lstsq(kept,x,rcond=None)[0]
        direct = np.linalg.norm(fitted@fitted.T-target)**2-np.linalg.norm(residual)**2
        np.testing.assert_allclose(gain[j], direct, rtol=2e-11, atol=2e-10)
    return 'PASS: all seven random single-leaf increments match direct LS/tensor reconstruction'


def main():
    root = Path('tmp/exp274')
    assert not (root/'summary.json').exists()
    root.mkdir(parents=True, exist_ok=True)
    started = time.perf_counter()
    formula_test = check_formula()
    sys.path.insert(0, 'tmp/competition_data_refresh/verifiers/dfthcsos')
    import verify
    from scoreinfra.dfthc_math import reconstruct_u_vectors
    with zipfile.ZipFile('tmp/exp258/submission.zip') as archive:
        raw = archive.read('dfthcsos/submission.npz')
    sha = hashlib.sha256(raw).hexdigest()
    assert sha == projection.SOURCE_SHA
    p = dict(np.load(io.BytesIO(raw)))
    inputs = verify.load_inputs(p)
    vectors = reconstruct_u_vectors(p['angle_words']/64,p['tree_edges'])
    vectors /= np.linalg.norm(vectors,axis=1,keepdims=True)
    i,j = np.tril_indices(76); scale = np.where(i==j,1.,np.sqrt(2.))
    dictionary = vectors[76:,i]*vectors[76:,j]*scale
    target = inputs.ref['tei'][i[:,None],j[:,None],i,j]*scale[:,None]*scale
    shift = np.outer(inputs.S[i,j]*scale,i==j); target += (shift+shift.T)/2
    all_x = np.concatenate([dictionary[127*g:127*(g+1)].T@p['W'][g] for g in range(9)],axis=1)
    residual = all_x@all_x.T-target
    parent_error2 = float(np.linalg.norm(residual))
    gains = np.empty(1143)
    for g in range(9):
        gains[127*g:127*(g+1)] = increments(dictionary[127*g:127*(g+1)].T,p['W'][g],residual)[0]
    _, costs, duplicate_costs, _ = assignment_costs(gains)
    rows, cols = linear_sum_assignment(costs)
    permutation = np.empty(9,dtype=int); permutation[cols] = rows
    selected=[]; removed=[]
    new = capacities(126)
    for target_group, source in enumerate(permutation):
        for residue in range(16):
            pool = [127*source+b for b in range(127) if (76+127*source+b)%16 == residue]
            order = sorted(pool,key=lambda k:gains[k],reverse=True)
            count = min(len(pool),new[target_group,residue])
            selected.extend(order[:count]); removed.extend(order[count:])
    selected=np.array(sorted(selected)); removed=np.array(sorted(removed))
    mapping=make_mapping(selected,permutation,p['W'])
    first=int(removed[np.argmin(gains[removed])]); g=first//127; leaf=first%127
    d=dictionary[127*g:127*(g+1)].T; old_x=d@p['W'][g]
    kept=np.delete(d,leaf,axis=1); new_x=kept@np.linalg.lstsq(kept,old_x,rcond=None)[0]
    direct_first=float(np.linalg.norm(residual+new_x@new_x.T-old_x@old_x.T)**2-parent_error2**2)
    np.testing.assert_allclose(direct_first,gains[first],rtol=1e-7,atol=1e-11)
    np.savez(root/'mapping.npz',mapping=mapping,selected_unique=selected,removed=removed,target_to_source_groups=permutation,initial_increments=gains)
    predicted2=float(parent_error2**2+gains[removed].sum())
    print(json.dumps(dict(stage='selection',parent_actual_error2_Ha=parent_error2,target_to_source_groups=permutation.tolist(),duplicate_slots=mapping.size-len(selected),initial_additive_increment=float(gains[removed].sum()),predicted_error_Ha=float(np.sqrt(max(0,predicted2))),first_removed=first,first_predicted_increment=float(gains[first]),first_direct_increment=direct_first,setup_seconds=time.perf_counter()-started)),flush=True)
    weights,groups=projection.project(dictionary,p['W'],mapping,permutation)
    offset=p['H2_I']-p['W'].sum(axis=1)
    words=np.concatenate([p['angle_words'][:76],p['angle_words'][76:][mapping].reshape(-1,75)])
    candidate=dict(p)
    candidate.update(W=weights,H2_I=offset[permutation]+weights.sum(axis=1),U=vectors[76:][mapping],angle_words=words)
    offset_error=float(np.max(np.abs(candidate['H2_I']-weights.sum(axis=1)-offset[permutation])))
    assert offset_error<2e-12
    np.savez(root/'warmstart.npz',**candidate)
    setup_seconds=time.perf_counter()-started
    before=time.perf_counter()
    metrics=verify.evaluate_words(verify.load_inputs(candidate),words,p['tree_edges'],7)
    metrics={k:bool(v) if isinstance(v,(bool,np.bool_)) else float(v) for k,v in metrics.items()}
    report=dict(source_npz_sha256=sha,mapping_npz_sha256=hashlib.sha256((root/'mapping.npz').read_bytes()).hexdigest(),candidate_npz_sha256=hashlib.sha256((root/'warmstart.npz').read_bytes()).hexdigest(),formula_test=formula_test,parent_actual_error2_Ha=parent_error2,target_to_source_groups=permutation.tolist(),unique_leaves=len(selected),duplicate_slots=mapping.size-len(selected),removed=removed.tolist(),initial_increments=gains.tolist(),initial_assignment_costs=costs.tolist(),initial_additive_increment=float(gains[removed].sum()),additive_predicted_squared_error_Ha2=predicted2,additive_predicted_error_Ha=float(np.sqrt(max(0,predicted2))),first_removed=first,first_predicted_increment=float(gains[first]),first_direct_increment=direct_first,groups=groups,native_offset_max_error=offset_error,official_metrics=metrics,official_accuracy_pass=bool(verify.passes_accuracy(metrics)),setup_and_fit_seconds=setup_seconds,official_accuracy_seconds=time.perf_counter()-before,elapsed_seconds=time.perf_counter()-started,scope='One initial grouped actual-tensor deletion approximation, one Hungarian assignment, one fixed-increment selection, one per-group LS projection, official accuracy only; no optimizer, loader compile, native verification or score')
    (root/'summary.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps({k:v for k,v in report.items() if k not in {'groups','initial_increments','initial_assignment_costs'}},indent=2))


if __name__=='__main__':main()
