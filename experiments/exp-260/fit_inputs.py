"""Add deterministic input-bit/global phase features and refit existing angles."""
from decimal import Decimal,localcontext
from fractions import Fraction
import hashlib
import json
from pathlib import Path
import sys

import kickmix as km
import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'exp-257'))
from fit import fit,candidate_text,rotation_cost,UNIT


def extra_phase(text,kind,coefficient):
    angle=(2*Fraction.from_float(float(coefficient)))%2
    if not angle:return text
    with localcontext() as context:
        context.prec=180
        number=format(Decimal(angle.numerator)/Decimal(angle.denominator),'f')
    if kind=='constant':tail=f'X q22\nZ_POW q22 {number}\nX q22\n'
    else:tail=f'Z_POW q{int(kind)} {number}\n'
    return text+tail


def run(feature_dir,output):
    feature_dir=Path(feature_dir);root=Path(output)
    assert not root.exists(),'Use a new output directory'
    root.mkdir(parents=True)
    metadata=json.loads((feature_dir/'metadata.json').read_text())
    assert hashlib.sha256((feature_dir/'features.npz').read_bytes()).hexdigest()==metadata['feature_file_sha256']
    assert hashlib.sha256((feature_dir/'source.kmx').read_bytes()).hexdigest()==metadata['source_kmx_sha256']
    with np.load(feature_dir/'features.npz') as data:
        base=data['F'];error=data['base_error_turns'];tolerance=data['tolerance_turns']
        coefficients=data['coeff_turns'];lines=data['rotation_lines']
    assert len(error)==3133452 and base.shape==(len(error),33)
    text=(feature_dir/'source.kmx').read_text()
    original=km.Circuit(text).operation_statistics()
    old_t=int(original.num_t_like)
    margin=float(np.min(tolerance-np.abs(error)))
    xs=np.arange(1,len(error)+1,dtype=np.uint64)
    augmented=np.empty((len(error),34),dtype=np.uint8);augmented[:,:33]=base
    coeff=np.r_[coefficients,0.]
    targets=[()]+[(int(i),) for i in np.argsort(np.abs(coefficients))[:6]]
    report=dict(parent_sha256=metadata['source_sha256'],scope='Fixed HMR0 branch feature LP, not native validation',
                input_count=len(error),baseline_margin_turns=margin,trials=[],status='running')
    for kind in ['constant']+list(range(22)):
        augmented[:,33]=1 if kind=='constant' else ((xs>>kind)&1).astype(np.uint8)
        for dropped in targets:
            label=f'{kind}_'+('control' if not dropped else f'drop{dropped[0]}')
            delta,record=fit(augmented,error,tolerance,coeff,dropped,bound=None)
            record.update(name=label,extra_feature=kind,dropped_rotation_indices=list(dropped))
            if delta is not None:
                modified=candidate_text(text,lines,delta[:33],dropped)
                modified=extra_phase(modified,kind,UNIT*delta[33])
                circuit=km.Circuit(modified);stats=circuit.operation_statistics()
                count=int(stats.num_z_pow(min_clifford_hierarchy_level=4))
                t_change=int(stats.num_t_like)-old_t
                gain=rotation_cost(33,margin)-rotation_cost(count,record['min_slack_turns'])-t_change
                assert circuit.num_qubits==36 and int(stats.num_toffoli_like)==1621
                record.update(rotations=count,predicted_rotation_t_gain=gain,
                              added_phase_turns=float(UNIT*delta[33]))
                if gain>1.:
                    path=root/f'{label}.kmb';circuit.to_file(path,format='kmb')
                    record.update(candidate_file=path.name,candidate_sha256=hashlib.sha256(path.read_bytes()).hexdigest())
            report['trials'].append(record)
            (root/'summary.json').write_text(json.dumps(report,indent=2)+'\n')
            print(json.dumps({k:v for k,v in record.items() if k!='iterations'}),flush=True)
    report['status']='complete'
    (root/'summary.json').write_text(json.dumps(report,indent=2)+'\n')


if __name__=='__main__':run(*sys.argv[1:])
