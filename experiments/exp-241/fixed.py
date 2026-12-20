"""Refine fixed-angle Chemistry factors in orthonormal block coordinates."""
import io
import json
from pathlib import Path
import sys
import time
import zipfile

import numpy as np
from scipy.optimize import minimize

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'exp-210'))
from column_screen import prepare


class Model:
    def __init__(self,gram,rhs,start,error):
        self.gram,self.rhs = gram,rhs
        self.shape = start.shape
        self.anchor = start@start.transpose(0,2,1)
        self.anchor_gradient = self.apply(self.anchor)-rhs
        self.error2 = error**2

    def apply(self,b):
        return np.sum(self.gram@b[None]@self.gram.transpose(0,1,3,2),axis=1)

    def evaluate(self,y):
        u = y.reshape(self.shape)
        delta = u@u.transpose(0,2,1)-self.anchor
        update = self.apply(delta)
        error2 = self.error2+np.sum(delta*(2*self.anchor_gradient+update))
        gradient = (self.anchor_gradient+update)@u
        return float(error2/4),gradient.ravel()


def run(archive,verifier_dir,previous,output,maxiter=300):
    started = time.perf_counter()
    with zipfile.ZipFile(archive) as z:
        p = dict(np.load(io.BytesIO(z.read('dfthcsos/submission.npz'))))
    with np.load(previous) as data:
        p['W'] = data['W']
        if 'angle_words' in data.files: p['angle_words'] = data['angle_words']
    p['H2_I'] = np.zeros((p['W'].shape[0],p['W'].shape[2]))
    payload,source = io.BytesIO(),io.BytesIO()
    np.savez(payload,**p)
    with zipfile.ZipFile(source,'w') as z:
        z.writestr('dfthcsos/submission.npz',payload.getvalue())
    _,_,_,_,_,_,gram,rhs,transform,initial,residual = prepare(source,verifier_dir)
    error = residual(initial@initial.transpose(0,2,1))
    model = Model(gram,rhs,initial,error)
    report = dict(initial_error=error,shape=list(initial.shape),iterations=[],evaluations=0)
    root = Path(output)
    root.mkdir(parents=True,exist_ok=True)
    iteration = 0
    def objective(y):
        report['evaluations'] += 1
        return model.evaluate(y)
    def callback(y):
        nonlocal iteration
        iteration += 1
        if iteration%25==0:
            value,gradient = model.evaluate(y)
            row = dict(iteration=iteration,error=float(np.sqrt(max(0,4*value))),
                       gradient_inf=float(np.max(np.abs(gradient))),seconds=time.perf_counter()-started)
            report['iterations'].append(row)
            print(json.dumps(row),flush=True)
    print('initial',error,'parameters',initial.size,flush=True)
    result = minimize(objective,initial.ravel(),jac=True,method='L-BFGS-B',callback=callback,
                      options=dict(maxiter=int(maxiter),maxcor=20,maxls=60,ftol=1e-16,gtol=1e-11))
    u = result.x.reshape(initial.shape)
    direct = residual(u@u.transpose(0,2,1))
    projected,_ = model.evaluate(result.x)
    np.testing.assert_allclose(direct**2,4*projected,atol=1e-10,rtol=1e-7)
    assert direct<=error+1e-9
    w = np.linalg.solve(transform,u)
    np.savez(root/'best.npz',W=w,angle_words=p['angle_words'],error_2=direct)
    report.update(final_error=direct,anchored_error=float(np.sqrt(max(0,4*projected))),
                  iteration_count=result.nit,reason=str(result.message),success=bool(result.success),
                  seconds=time.perf_counter()-started)
    (root/'summary.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report),flush=True)


if __name__=='__main__':
    run(*sys.argv[1:5],maxiter=int(sys.argv[5]) if len(sys.argv)>5 else 300)
