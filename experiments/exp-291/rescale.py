"""Chemistry group rescaling with inverse native offsets; fixed words/loaders."""
from pathlib import Path
import hashlib
import json
import sys
import time

import numpy as np
from scipy.optimize import minimize

SOURCE_SHA = '06e259ba9cfda30b26905149977e8ab8e0bf294247a00de488081d7c73e69e30'


def norm_model(a, weights, offsets, lambda_h1, gap_constant):
    """a=s²; w'=s*w and native offset'=offset/s keep offset*X fixed."""
    a = np.asarray(a)
    assert np.all(a > 0)
    absolute = np.abs(weights).sum(axis=1)
    signed = weights.sum(axis=1)
    shifted = offsets + a[:, None] * signed
    z = a[:, None] * absolute + np.abs(shifted)
    dz = absolute + np.sign(shifted) * signed
    f = float(np.sum(z*z/a[:, None])/4)
    df = np.sum(2*z*dz/a[:, None] - z*z/a[:, None]**2, axis=1)/4
    native_norm = np.sum(offsets*offsets, axis=1)
    gap = float(gap_constant + .5*np.sum(native_norm/a))
    dg = -.5*native_norm/a**2
    lam = lambda_h1 + f
    value = gap*(2*lam-gap)
    gradient = 2*dg*(lam-gap) + 2*gap*df
    return value, gradient, gap, lam


def error_model(a, initial_squared, linear, gram):
    delta = np.asarray(a)-1
    return float(initial_squared+2*linear@delta+delta@gram@delta), 2*(linear+gram@delta)


def main():
    started = time.perf_counter()
    root = Path('tmp/exp291')
    assert not root.exists(), 'Fresh output only'
    root.mkdir()
    source = Path('tmp/exp258/inputs/submission.npz')
    assert hashlib.sha256(source.read_bytes()).hexdigest() == SOURCE_SHA
    with np.load(source) as z:
        parent = dict(z)
    sys.path.insert(0, 'tmp/competition_data_refresh/verifiers/dfthcsos')
    import verify
    from scoreinfra.dfthc_math import reconstruct_u_vectors, reconstruct_x, lambda_h2
    inp = verify.load_inputs(parent)
    words, edges = parent['angle_words'], parent['tree_edges']
    metrics = verify.evaluate_words(inp, words, edges, 7)
    assert verify.passes_accuracy(metrics)
    vectors = reconstruct_u_vectors(words/64, edges)[76:].reshape(9,127,76)
    i,j = np.tril_indices(76)
    scale = np.where(i==j,1.,np.sqrt(2.))
    x = reconstruct_x(vectors, inp.w)
    packed = (x[...,i,j]*scale).reshape(9,45,-1)
    target = inp.ref['tei'][i[:,None],j[:,None],i,j]*scale[:,None]*scale
    shift = np.outer(inp.S[i,j]*scale,i==j)
    target += (shift+shift.T)/2
    flat = packed.reshape(-1,len(i))
    residual = flat.T@flat-target
    initial_squared = float(np.sum(residual*residual))
    np.testing.assert_allclose(np.sqrt(initial_squared),metrics['error_2'],atol=1e-10)
    cross = np.einsum('rci,sdi->rscd',packed,packed,optimize=True)
    gram = np.sum(cross*cross,axis=(2,3))
    linear = np.einsum('rci,ij,rcj->r',packed,residual,packed,optimize=True)
    h1 = metrics['Lambda']-lambda_h2(inp.w,inp.W)
    gap_constant = metrics['E_gap']-.5*np.sum(inp.W**2)
    value,_,_,_ = norm_model(np.ones(9),inp.w,inp.W,h1,gap_constant)
    np.testing.assert_allclose(np.sqrt(value),metrics['lambda_eff'],atol=1e-8)
    initial_value = value
    tolerance_squared = .02**2
    # Tighten the numerical constraint by 1e-12 Ha, below the parent's slack.
    limit = (.02-1e-12)**2
    def objective(a):
        value,gradient,_,_ = norm_model(a,inp.w,inp.W,h1,gap_constant)
        return value/initial_value, gradient/initial_value
    def accuracy(a):
        error,gradient = error_model(a,initial_squared,linear,gram)
        return (limit-error)/tolerance_squared, -gradient/tolerance_squared
    # Domain guards are independently checked again by the official evaluator.
    def domain(a):
        _,_,gap,lam = norm_model(a,inp.w,inp.W,h1,gap_constant)
        return np.array([gap,2*lam-gap])
    print(json.dumps(dict(stage='initial',metrics=metrics,setup_seconds=time.perf_counter()-started)),flush=True)
    best = np.ones(9)
    attempts=[]
    for radius in (.001,.01,.1):
        result = minimize(objective,best,jac=True,method='SLSQP',bounds=[(1-radius,1+radius)]*9,
                          constraints=[dict(type='ineq',fun=lambda a:accuracy(a)[0],jac=lambda a:accuracy(a)[1]),
                                       dict(type='ineq',fun=domain)],
                          options=dict(maxiter=300,ftol=1e-13))
        error,_ = error_model(result.x,initial_squared,linear,gram)
        value,_,gap,lam = norm_model(result.x,inp.w,inp.W,h1,gap_constant)
        accepted = bool(error <= limit and gap>0 and 2*lam>gap and objective(result.x)[0]<objective(best)[0])
        if accepted: best=result.x.copy()
        attempts.append(dict(radius=radius,success=bool(result.success),message=str(result.message),iterations=int(result.nit),
                             predicted_error2_Ha=float(np.sqrt(max(0,error))),lambda_eff=float(np.sqrt(max(0,value))),
                             accepted=accepted,scales_squared=result.x.tolist()))
    s = np.sqrt(best)
    candidate = dict(parent,W=inp.w*s[:,None,None],H2_I=inp.W/s[:,None]+np.sum(inp.w*s[:,None,None],axis=1))
    new_inputs = verify.load_inputs(candidate)
    np.testing.assert_allclose(reconstruct_x(vectors,new_inputs.w)*new_inputs.W[:,:,None,None],
                               x*inp.W[:,:,None,None],atol=1e-12,rtol=1e-11)
    actual = verify.evaluate_words(new_inputs,words,edges,7)
    predicted,_ = error_model(best,initial_squared,linear,gram)
    np.testing.assert_allclose(actual['error_2'],np.sqrt(predicted),atol=1e-9)
    np.testing.assert_allclose(actual['error_1'],metrics['error_1'],atol=1e-10)
    predicted_value,_,_,_ = norm_model(best,inp.w,inp.W,h1,gap_constant)
    np.testing.assert_allclose(actual['lambda_eff'],np.sqrt(predicted_value),atol=1e-8)
    assert hashlib.sha256(source.read_bytes()).hexdigest()==SOURCE_SHA
    feasible=bool(verify.passes_accuracy(actual))
    improved=bool(feasible and actual['lambda_eff']<metrics['lambda_eff']-1e-10)
    if improved: np.savez(root/'candidate.npz',**candidate)
    report=dict(source_npz_sha256=SOURCE_SHA,baseline_metrics=metrics,candidate_metrics=actual,
                attempts=attempts,scales_squared=best.tolist(),feasible=feasible,improved=improved,
                fractional_component_cost_gain=1-actual['lambda_eff']/metrics['lambda_eff'],
                words_and_loaders_unchanged=True,one_body_shift_preserved=True,
                elapsed_seconds=time.perf_counter()-started,
                scope='Official word-level metrics only; no native verification, archive or submission yet')
    (root/'summary.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report),flush=True)


if __name__=='__main__': main()
