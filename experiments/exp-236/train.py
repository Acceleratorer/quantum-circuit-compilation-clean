"""Jointly train continuous chemistry vectors and weights from exp-228."""
import io
import hashlib
import json
from pathlib import Path
import sys
import time
import zipfile
import numpy as np
from scipy.optimize import minimize
from continuous import Model


def initialize(archive,verifier_dir,previous):
    sys.path.insert(0,verifier_dir)
    import verify
    from scoreinfra.dfthc_math import reconstruct_u_vectors
    with zipfile.ZipFile(archive) as z:
        p = dict(np.load(io.BytesIO(z.read('dfthcsos/submission.npz'))))
    inputs = verify.load_inputs(p)
    data = np.load(previous)
    words = data['angle_words'] if 'angle_words' in data.files else p['angle_words']
    all_vectors = reconstruct_u_vectors(words/64,p['tree_edges'])
    vec = all_vectors[76:]
    i,j = np.tril_indices(76)
    scale = np.where(i==j,1.,np.sqrt(2.))
    leaves = vec[:,i]*vec[:,j]*scale
    if 'groups' in data.files:
        groups = data['groups']
        root = np.linalg.qr(leaves.T,mode='reduced')[0]
        transform = data['blocks']@(root.T@leaves.T)[:,groups].transpose(1,0,2)
        d,v = np.linalg.eigh(data['covariances'])
        columns = int(data['columns']) if 'columns' in data.files else 19
        w = np.linalg.solve(transform,v[:,:,-columns:]*np.sqrt(np.maximum(d[:,None,-columns:],0)))
        initial_u = vec[groups]
    else:
        w = data['W']
        initial_u = vec.reshape(*w.shape[:2],76)
    target = inputs.ref['tei'][i[:,None],j[:,None],i,j]*scale[:,None]*scale
    shift = np.outer(inputs.S[i,j]*scale,i==j)
    target += (shift+shift.T)/2
    return inputs,all_vectors[:76],initial_u,w,target,float(data['error_2'])


def run(archive,verifier_dir,previous,output,maxiter=100,warm_start=None):
    started = time.perf_counter()
    inputs,one_body,u,w,target,initial = initialize(archive,verifier_dir,previous)
    provenance = None
    if warm_start is not None:
        source = Path(warm_start)
        assert source.resolve()!=Path(output).resolve(),'Use a separate output for the new run'
        with np.load(source/'best.npz') as data:
            assert data['U'].shape==u.shape and data['W'].shape==w.shape
            assert data['one_body'].shape==one_body.shape
            u,w,one_body = data['U'].copy(),data['W'].copy(),data['one_body'].copy()
        prior = json.loads((source/'summary.json').read_text())
        initial = prior['final_error'] if 'final_error' in prior else prior['checkpoint_error']
        with (source/'best.npz').open('rb') as stream:
            digest = hashlib.file_digest(stream,'sha256').hexdigest()
        provenance = dict(directory=str(source),npz_sha256=digest,optimizer_history_reset=True)
    model = Model(target,76,w.shape,float(np.sqrt(np.mean(w*w))))
    y = model.pack(u,w)
    np.testing.assert_allclose(model.direct_error(y),initial,atol=1e-9)
    best = dict(value=np.inf,y=y.copy())
    last = {}
    report = dict(shape=list(w.shape),initial_error=initial,iterations=[],evaluations=0,
                  parameters=len(y),weight_scale=model.weight_scale)
    if provenance is not None: report['warm_start'] = provenance
    output = Path(output)
    output.mkdir(parents=True,exist_ok=True)
    def objective(z):
        value,gradient = model.evaluate(z)
        report['evaluations'] += 1
        last.update(x=z.copy(),value=value)
        if value<best['value']:
            best.update(value=value,y=z.copy())
        return value,gradient
    iteration = 0
    def checkpoint():
        a,b,_ = model.unpack(best['y'])
        np.savez(output/'best.npz',U=a,W=b,one_body=one_body)
        report['checkpoint_error'] = float(np.sqrt(max(0,4*best['value'])))
        (output/'summary.json').write_text(json.dumps(report,indent=2))
    def callback(z):
        nonlocal iteration
        iteration += 1
        if iteration%10==0:
            if not np.array_equal(z,last['x']): objective(z)
            error = float(np.sqrt(max(0,4*last['value'])))
            report['iterations'].append(dict(iteration=iteration,error=error,
                seconds=time.perf_counter()-started))
            checkpoint()
            print(iteration,error,flush=True)
    print('initial',initial,'parameters',len(y),'weight_scale',model.weight_scale,flush=True)
    result = minimize(objective,y,jac=True,method='L-BFGS-B',callback=callback,
                      options=dict(maxiter=int(maxiter),maxcor=15,maxls=40,ftol=1e-14,gtol=1e-8))
    report.update(iteration_count=result.nit,reason=result.message,
                  final_error=model.direct_error(best['y']),seconds=time.perf_counter()-started)
    checkpoint()
    print(json.dumps({k:v for k,v in report.items() if k!='iterations'}),flush=True)


if __name__=='__main__':
    run(*sys.argv[1:5],maxiter=int(sys.argv[5]) if len(sys.argv)>5 else 100,
        warm_start=sys.argv[6] if len(sys.argv)>6 else None)
