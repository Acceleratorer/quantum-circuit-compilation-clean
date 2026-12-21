"""Constraint generation for dropping benign InvSqrt phase rotations."""
from decimal import Decimal,localcontext
from fractions import Fraction
import hashlib
import json
import math
from pathlib import Path
import sys

import kickmix as km
import numpy as np
from scipy.optimize import linprog

UNIT=2.**-38


def residuals(features,delta,error,tolerance):
    updated=error.copy()
    for start in range(0,len(error),65536):
        stop=min(start+65536,len(error))
        updated[start:stop]+=UNIT*(features[start:stop]@delta)
    return tolerance-np.abs(updated)


def fit(features,error,tolerance,coefficients,dropped=(),limit=20,bound=512.):
    n,p=features.shape
    original=tolerance-np.abs(error)
    count=min(2500,n)
    selected=set(np.argpartition(original,count-1)[:count].tolist())
    selected.update(np.linspace(0,n-1,min(3000,n),dtype=int).tolist())
    bounds=[((None,None) if bound is None else (-bound,bound)) for _ in range(p)]+[(0.,None)]
    for index in dropped:
        value=-float(coefficients[index])/UNIT
        bounds[index]=(value,value)
    log=[]
    for iteration in range(limit):
        ids=np.array(sorted(selected),dtype=int)
        f=features[ids].astype(float)
        ones=np.ones((len(ids),1))
        a=np.concatenate([np.concatenate([f,ones],axis=1),np.concatenate([-f,ones],axis=1)])
        b=np.concatenate([(tolerance[ids]-error[ids])/UNIT,(tolerance[ids]+error[ids])/UNIT])
        objective=np.zeros(p+1);objective[-1]=-1.
        solved=linprog(objective,A_ub=a,b_ub=b,bounds=bounds,method='highs',
                       options={'primal_feasibility_tolerance':1e-9,'dual_feasibility_tolerance':1e-9})
        row=dict(iteration=iteration,constraints=len(ids),solver_status=int(solved.status))
        log.append(row)
        if not solved.success:
            return None,dict(status='lp_failed',solver_message=solved.message,iterations=log)
        delta=solved.x[:-1]
        slack=residuals(features,delta,error,tolerance)
        minimum=float(slack.min())
        row.update(proposed_slack_units=float(solved.x[-1]),full_domain_slack_units=minimum/UNIT,
                   worst_x=int(slack.argmin())+1)
        if minimum/UNIT>=solved.x[-1]-1e-5:
            return delta,dict(status='full_feature_domain_checked',min_slack_turns=minimum,iterations=log)
        worst=np.argpartition(slack,min(2048,n)-1)[:min(2048,n)]
        old=len(selected);selected.update(worst.tolist())
        if len(selected)==old:
            return None,dict(status='constraint_generation_stalled',iterations=log)
    return None,dict(status='iteration_limit',iterations=log)


def rotation_cost(count,margin):
    if margin<=0:return float('inf')
    return count*(.56*math.log2(count/(math.pi*margin))+5.3)


def candidate_text(text,lines,delta,dropped):
    source=text.splitlines()
    dropped=set(dropped)
    for index,(line,change) in enumerate(zip(lines,delta)):
        tokens=source[int(line)].split()
        assert tokens[0]=='Z_POW' and 'if' not in tokens
        if index in dropped:
            source[int(line)]=''
            continue
        angle=(Fraction(tokens[2])+2*Fraction.from_float(float(UNIT*change)))%2
        with localcontext() as context:
            context.prec=180
            rendered=format(Decimal(angle.numerator)/Decimal(angle.denominator),'f')
        tokens[2]=rendered
        source[int(line)]=' '.join(tokens)
    return '\n'.join(line for line in source if line)+'\n'


def run(feature_dir,source_kmx,output,drop_count=33):
    root=Path(output)
    assert not root.exists(),'Use a new output directory'
    root.mkdir(parents=True)
    feature_dir=Path(feature_dir)
    metadata=json.loads((feature_dir/'metadata.json').read_text())
    assert metadata['source_kmx_sha256']==hashlib.sha256(Path(source_kmx).read_bytes()).hexdigest()
    assert metadata['feature_file_sha256']==hashlib.sha256((feature_dir/'features.npz').read_bytes()).hexdigest()
    with np.load(feature_dir/'features.npz') as data:
        f=data['F'];error=data['base_error_turns'];tol=data['tolerance_turns']
        coeff=data['coeff_turns'];lines=data['rotation_lines']
    assert f.shape==(len(error),len(coeff)) and len(tol)==len(error)
    assert metadata['input_count']==len(error)
    baseline=float(np.min(tol-np.abs(error)))
    assert baseline>0 and len(coeff)==33
    text=Path(source_kmx).read_text()
    report=dict(scope='Feature-domain LP only; requires independent native validation',
                source_kmx_sha256=hashlib.sha256(Path(source_kmx).read_bytes()).hexdigest(),
                input_count=len(error),baseline_margin_turns=baseline,
                coefficient_change_bounds='unbounded',phase_branch='fixed original modulo representative',trials=[])
    tests=[()]+[(int(i),) for i in np.argsort(np.abs(coeff))[:int(drop_count)]]
    for dropped in tests:
        label='control' if not dropped else 'drop_'+'_'.join(map(str,dropped))
        delta,row=fit(f,error,tol,coeff,dropped,bound=None)
        row.update(name=label,dropped_rotation_indices=list(dropped))
        if delta is not None:
            new_count=len(coeff)-len(dropped)
            gain=rotation_cost(len(coeff),baseline)-rotation_cost(new_count,row['min_slack_turns'])
            row.update(predicted_rotation_t_gain=gain,remaining_rotations=new_count)
            row['max_coefficient_change_turns']=float(np.max(np.abs(delta*UNIT)))
            if gain>0.1:
                circuit=km.Circuit(candidate_text(text,lines,delta,dropped))
                path=root/f'{label}.kmb';circuit.to_file(path,format='kmb')
                row.update(candidate_file=path.name,candidate_sha256=hashlib.sha256(path.read_bytes()).hexdigest())
        report['trials'].append(row)
        (root/'summary.json').write_text(json.dumps(report,indent=2)+'\n')
        print(json.dumps({k:v for k,v in row.items() if k!='iterations'}),flush=True)
    return report


if __name__=='__main__':run(*sys.argv[1:])
