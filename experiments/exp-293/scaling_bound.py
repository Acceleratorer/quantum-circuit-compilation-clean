"""Numerical resource bound for positive Chemistry group scaling with inverse offsets."""
from pathlib import Path
import hashlib
import json
import sys

import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'exp-291'))
from rescale import SOURCE_SHA,norm_model


def group_minimum(weights,offsets,lower,upper):
    """Global scalar minimum of the exact piecewise a*A+B+C/a norm."""
    assert 0<lower<=upper
    absolute=np.abs(weights).sum(axis=0)
    signed=weights.sum(axis=0)
    roots=-offsets[signed!=0]/signed[signed!=0]
    events=np.unique(np.r_[lower,roots[(roots>lower)&(roots<upper)],upper])
    candidates=list(events)
    c=float(np.sum(offsets**2)/4)
    for lo,hi in zip(events[:-1],events[1:]):
        midpoint=(lo+hi)/2
        signs=np.sign(offsets+midpoint*signed)
        quadratic=float(np.sum((absolute+signs*signed)**2)/4)
        if quadratic>0:
            stationary=np.sqrt(c/quadratic)
            if lo<stationary<hi:candidates.append(stationary)
    def value(a):return float(np.sum((a*absolute+np.abs(offsets+a*signed))**2)/(4*a))
    values=[value(a) for a in candidates]
    index=int(np.argmin(values))
    return values[index],float(candidates[index])


def intervals(initial,linear,gram,limit):
    eigenvalues=np.linalg.eigvalsh(gram)
    assert eigenvalues[0]>eigenvalues[-1]*1e-12
    inverse=np.linalg.solve(gram,np.eye(len(gram)))
    center=-inverse@linear
    radius_squared=float(limit-initial+linear@inverse@linear)
    assert radius_squared>=0
    halfwidth=np.sqrt(radius_squared*np.diag(inverse))
    return 1+center-halfwidth,1+center+halfwidth


def main():
    root=Path('tmp/exp293');assert not root.exists();root.mkdir()
    source=Path('tmp/exp258/inputs/submission.npz')
    assert hashlib.sha256(source.read_bytes()).hexdigest()==SOURCE_SHA
    with np.load(source) as z:parent=dict(z)
    original=Path('tmp/exp292/model.npz')
    with np.load(original) as z:model=dict(z)
    prior=json.loads(Path('tmp/exp292/summary.json').read_text())
    assert prior['source_npz_sha256']==SOURCE_SHA
    baseline=prior['baseline_metrics']
    sys.path.insert(0,'tmp/competition_data_refresh/verifiers/dfthcsos')
    import verify
    from scoreinfra.dfthc_math import lambda_h2
    w,v,_,_=verify.native_inputs(parent)
    h1=baseline['Lambda']-lambda_h2(w,v)
    gap_constant=baseline['E_gap']-.5*np.sum(v*v)
    val,_,_,_=norm_model(np.ones(9),w,v,h1,gap_constant)
    np.testing.assert_allclose(np.sqrt(val),baseline['lambda_eff'],atol=1e-8)
    lower,upper=intervals(float(model['initial_squared']),model['linear'],model['gram'],verify.ERROR_2_THRESHOLD**2)
    assert np.all(lower>0)
    rows=[]
    for group in range(9):
        value,argmin=group_minimum(w[group],v[group],lower[group],upper[group])
        rows.append(dict(group=group,lower_a=float(lower[group]),upper_a=float(upper[group]),
                         relaxed_minimum_lambda_h2=value,argmin_a=argmin))
    # Independent coordinate minima relax all coupling between scale variables.
    lambda_lower=h1+sum(r['relaxed_minimum_lambda_h2'] for r in rows)
    maximum_gap=float(gap_constant+.5*np.sum(np.sum(v*v,axis=1)/lower))
    floor=float(verify.E_GAP_FLOOR)
    assert floor>0 and maximum_gap<lambda_lower
    assert lambda_lower<=baseline['Lambda']+1e-9
    effective_lower=float(np.sqrt(floor*(2*lambda_lower-floor)))
    aggregate_upper=float(33.68499*(baseline['lambda_eff']/effective_lower)**(1/3))
    report=dict(source_npz_sha256=SOURCE_SHA,cached_model_sha256=hashlib.sha256(original.read_bytes()).hexdigest(),
                verifier_sha256=hashlib.sha256(Path(verify.__file__).read_bytes()).hexdigest(),
                baseline_lambda_eff=baseline['lambda_eff'],baseline_metrics=baseline,groups=rows,
                lambda_lower_bound=lambda_lower,energy_gap_lower_floor=floor,energy_gap_relaxed_upper=maximum_gap,
                lambda_eff_lower_bound=effective_lower,conditional_aggregate_upper_from_33_68499=aggregate_upper,
                comparison_leader_score=36.97325,cannot_reach_recorded_leader_by_this_class_alone=aggregate_upper<36.97325,
                numerical_bound_not_formal_proof=True,
                rejected_exp292_reason=verify._floor_rejection_reasons(prior['candidate_metrics']),
                scope='All positive per-group scalings with inverse native offsets, same words/loaders and other portfolio components. '
                      'Necessary scalar intervals from the full quadratic accuracy ellipsoid; coordinate norm minima relax coupling. '
                      'Strict official energy-gap floor enforced in the bound. No general Chemistry or joint-family exclusion.')
    (root/'summary.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report),flush=True)


if __name__=='__main__':main()
