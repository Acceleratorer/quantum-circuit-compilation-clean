"""Direct ellipsoid support step for the fixed-word Chemistry rescaling model."""
from pathlib import Path
import hashlib
import json
import sys
import time

import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'exp-291'))
from rescale import SOURCE_SHA,norm_model,error_model


def support_step(initial_squared,linear,gram,gradient,limit):
    """Minimize gradient·delta over the anchored quadratic error ellipsoid."""
    eigenvalues=np.linalg.eigvalsh(gram)
    assert eigenvalues[0]>eigenvalues[-1]*1e-12, 'Rank/conditioning needs a separate treatment'
    inverse_linear=np.linalg.solve(gram,linear)
    inverse_gradient=np.linalg.solve(gram,gradient)
    radius_squared=float(limit-initial_squared+linear@inverse_linear)
    assert radius_squared>=0
    directional_norm=float(gradient@inverse_gradient)
    assert directional_norm>0
    center=-inverse_linear
    step=center-np.sqrt(radius_squared/directional_norm)*inverse_gradient
    return step,dict(condition_number=float(eigenvalues[-1]/eigenvalues[0]),
                     ellipsoid_radius_squared=radius_squared,
                     center=center.tolist(),linear_objective_change=float(gradient@step))


def main():
    started=time.perf_counter()
    root=Path('tmp/exp292')
    assert not root.exists(), 'Fresh output only'
    root.mkdir()
    source=Path('tmp/exp258/inputs/submission.npz')
    assert hashlib.sha256(source.read_bytes()).hexdigest()==SOURCE_SHA
    with np.load(source) as z: parent=dict(z)
    prior=json.loads(Path('tmp/exp291/summary.json').read_text())
    assert prior['source_npz_sha256']==SOURCE_SHA and prior['improved'] is False
    metrics=prior['baseline_metrics']
    sys.path.insert(0,'tmp/competition_data_refresh/verifiers/dfthcsos')
    import verify
    from scoreinfra.dfthc_math import reconstruct_u_vectors,reconstruct_x,lambda_h2
    inp=verify.load_inputs(parent)
    vectors=reconstruct_u_vectors(parent['angle_words']/64,parent['tree_edges'])
    vectors/=np.linalg.norm(vectors,axis=1,keepdims=True)
    body=vectors[76:].reshape(9,127,76)
    matrices=reconstruct_x(body,inp.w)
    i,j=np.tril_indices(76);scale=np.where(i==j,1.,np.sqrt(2.))
    x=(matrices[...,i,j]*scale).reshape(9,45,-1)
    target=inp.ref['tei'][i[:,None],j[:,None],i,j]*scale[:,None]*scale
    shift=np.outer(inp.S[i,j]*scale,i==j);target+=(shift+shift.T)/2
    flat=x.reshape(-1,len(i));residual=flat.T@flat-target
    initial=float(np.sum(residual*residual))
    np.testing.assert_allclose(np.sqrt(initial),metrics['error_2'],atol=1e-10)
    cross=np.einsum('rci,sdi->rscd',x,x,optimize=True)
    gram=np.sum(cross*cross,axis=(2,3))
    linear=np.einsum('rci,ij,rcj->r',x,residual,x,optimize=True)
    h1=metrics['Lambda']-lambda_h2(inp.w,inp.W)
    gap_constant=metrics['E_gap']-.5*np.sum(inp.W**2)
    value,gradient,_,_=norm_model(np.ones(9),inp.w,inp.W,h1,gap_constant)
    np.testing.assert_allclose(np.sqrt(value),metrics['lambda_eff'],atol=1e-8)
    limit=(.02-1e-12)**2
    step,diagnostics=support_step(initial,linear,gram,gradient,limit)
    best=np.ones(9);best_value=value;trials=[]
    for fraction in (1.,.999,.99,.9,.5,.25,.125):
        a=1+fraction*step
        if np.any(a<=0):continue
        error,_=error_model(a,initial,linear,gram)
        val,_,gap,lam=norm_model(a,inp.w,inp.W,h1,gap_constant)
        feasible=bool(error<=limit and gap>0 and 2*lam>gap)
        if feasible and val<best_value:best,best_value=a.copy(),val
        trials.append(dict(fraction=fraction,predicted_error2_Ha=float(np.sqrt(max(0,error))),
                           lambda_eff=float(np.sqrt(max(0,val))),feasible=feasible))
    s=np.sqrt(best)
    changed=bool(np.any(best!=1))
    actual=metrics
    if changed:
        candidate=dict(parent,W=inp.w*s[:,None,None],H2_I=inp.W/s[:,None]+np.sum(inp.w*s[:,None,None],axis=1))
        # Reuse the already checked reference/fixed shifts; native_inputs performs
        # the same stored-coordinate conversion used by load_inputs.
        from dataclasses import replace
        ww,vv,ss,beta=verify.native_inputs(candidate)
        new_inputs=replace(inp,params=candidate,w=ww,W=vv,S=ss,beta_1=beta)
        np.testing.assert_array_equal(ss,inp.S)
        assert beta==inp.beta_1
        np.testing.assert_allclose(reconstruct_x(body,ww)*vv[:,:,None,None],matrices*inp.W[:,:,None,None],atol=1e-12)
        actual=verify.evaluate_words(new_inputs,parent['angle_words'],parent['tree_edges'],7)
        predicted,_=error_model(best,initial,linear,gram)
        np.testing.assert_allclose(actual['error_2'],np.sqrt(predicted),atol=1e-10)
        np.testing.assert_allclose(actual['error_1'],metrics['error_1'],atol=1e-10)
        np.testing.assert_allclose(actual['lambda_eff'],np.sqrt(best_value),atol=1e-8)
    feasible=bool(verify.passes_accuracy(actual))
    improved=bool(feasible and actual['lambda_eff']<metrics['lambda_eff']-1e-10)
    if improved:np.savez(root/'candidate.npz',**candidate)
    ratio=metrics['lambda_eff']/actual['lambda_eff']
    report=dict(source_npz_sha256=SOURCE_SHA,baseline_metrics=metrics,candidate_metrics=actual,
                diagnostics=diagnostics,trials=trials,scales_squared=best.tolist(),
                feasible=feasible,improved=improved,elapsed_seconds=time.perf_counter()-started,
                projected_aggregate_gain_from_33_68499=33.68499*(ratio**(1/3)-1),
                projection_not_server_score=True,
                scope='Exact support solution for the linearized normalization objective on the quadratic accuracy ellipsoid. '
                      'Nonlinear normalization only checked at listed feasible line fractions; no global optimality, native or score claim.')
    if improved:report['candidate_npz_sha256']=hashlib.sha256((root/'candidate.npz').read_bytes()).hexdigest()
    assert hashlib.sha256(source.read_bytes()).hexdigest()==SOURCE_SHA
    (root/'summary.json').write_text(json.dumps(report,indent=2)+'\n')
    np.savez(root/'model.npz',initial_squared=initial,linear=linear,gram=gram,gradient=gradient)
    print(json.dumps(report),flush=True)


if __name__=='__main__':main()
