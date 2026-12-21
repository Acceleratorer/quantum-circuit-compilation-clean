"""Compare raw-vector radius initialization from one frozen Chemistry checkpoint."""
import hashlib
import json
from pathlib import Path
import sys
import time

import numpy as np
from scipy.optimize import minimize

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'exp-236'))
from continuous import Model
from train import initialize


def row_radii(w):
    sizes = np.linalg.norm(w,axis=-1,keepdims=True)
    positive = sizes[sizes>0]
    if not len(positive): return np.ones_like(sizes)
    radii = np.clip(sizes/np.median(positive),.5,2.)
    return radii/np.sqrt(np.mean(radii*radii))


def fit(model,u,w,one_body,radii,output,maxiter):
    started = time.perf_counter()
    y = model.pack(radii*u,w)
    initial = model.direct_error(y)
    best = dict(value=np.inf,y=y.copy())
    report = dict(initial_error=initial,iterations=[],evaluations=0,
                  initial_radius_min=float(radii.min()),initial_radius_max=float(radii.max()))
    output.mkdir()
    def objective(z):
        value,gradient = model.evaluate(z)
        report['evaluations'] += 1
        if value<best['value']: best.update(value=value,y=z.copy())
        return value,gradient
    def save():
        a,b,_ = model.unpack(best['y'])
        np.savez(output/'best.npz',U=a,W=b,one_body=one_body)
        report['checkpoint_error'] = float(np.sqrt(max(0,4*best['value'])))
        (output/'summary.json').write_text(json.dumps(report,indent=2)+'\n')
    iteration = 0
    def callback(z):
        nonlocal iteration
        iteration += 1
        if iteration%10==0:
            row = dict(iteration=iteration,error=float(np.sqrt(max(0,4*best['value']))))
            report['iterations'].append(row)
            save()
            print(output.name,json.dumps(row),flush=True)
    result = minimize(objective,y,jac=True,method='L-BFGS-B',callback=callback,
                      options=dict(maxiter=maxiter,maxcor=15,maxls=40,ftol=1e-14,gtol=1e-8))
    direct = model.direct_error(best['y'])
    np.testing.assert_allclose(direct**2,4*best['value'],atol=1e-9)
    assert direct<=initial+1e-9
    _,_,norms = model.unpack(best['y'])
    report.update(final_error=direct,iteration_count=result.nit,reason=str(result.message),
                  final_radius_min=float(norms.min()),final_radius_max=float(norms.max()),
                  seconds=time.perf_counter()-started)
    save()
    return report


def run(archive,verifier_dir,previous,checkpoint,output,maxiter=100):
    source = Path(checkpoint)
    prior = json.loads((source/'summary.json').read_text())
    assert 'final_error' in prior,'Use a completed, frozen checkpoint'
    with (source/'best.npz').open('rb') as stream:
        digest = hashlib.file_digest(stream,'sha256').hexdigest()
    with np.load(source/'best.npz') as data:
        u,w,one_body = data['U'].copy(),data['W'].copy(),data['one_body'].copy()
    _,old_body,old_u,old_w,target,_ = initialize(archive,verifier_dir,previous)
    assert u.shape==old_u.shape and w.shape==old_w.shape and one_body.shape==old_body.shape
    weight_scale = float(np.sqrt(np.mean(w*w)))
    model = Model(target,76,w.shape,weight_scale)
    initial = model.direct_error(model.pack(u,w))
    np.testing.assert_allclose(initial,prior['final_error'],atol=1e-9)
    scaled = row_radii(w)
    np.testing.assert_allclose(model.direct_error(model.pack(scaled*u,w)),initial,atol=1e-9)
    root = Path(output)
    assert not root.exists(),'Use a new output directory'
    root.mkdir(parents=True)
    report = dict(status='running',source_npz_sha256=digest,source_directory=str(source),
                  initial_error=initial,weight_scale=weight_scale,maxiter=int(maxiter),arms={})
    (root/'summary.json').write_text(json.dumps(report,indent=2)+'\n')
    for name,radii in [('unit',np.ones((*w.shape[:2],1))),('row_scaled',scaled)]:
        report['arms'][name] = fit(model,u,w,one_body,radii,root/name,int(maxiter))
        (root/'summary.json').write_text(json.dumps(report,indent=2)+'\n')
    with (source/'best.npz').open('rb') as stream:
        assert hashlib.file_digest(stream,'sha256').hexdigest()==digest,'Source checkpoint changed'
    report.update(status='complete',scaled_to_unit_error_ratio=(
        report['arms']['row_scaled']['final_error']/report['arms']['unit']['final_error']))
    (root/'summary.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report),flush=True)


if __name__=='__main__': run(*sys.argv[1:6],maxiter=int(sys.argv[6]) if len(sys.argv)>6 else 100)
