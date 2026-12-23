"""Screen all single-rotation deletions on the changed numerical phase basis."""
import json
from pathlib import Path
import sys

import kickmix as km
import numpy as np

from sample_basis import NEW, sha
sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'exp-257'))
from fit import UNIT, candidate_text, fit, rotation_cost


def main():
    root = Path('tmp/exp321')
    basis = json.loads((root/'basis.json').read_text())
    assert basis['status'] == 'complete' and basis['sources'][1]['source_sha256'] == NEW
    assert sha(root/'features.npz') == basis['new_feature_file_sha256']
    assert sha(root/'source.kmx') == basis['new_kmx_sha256']
    with np.load(root/'features.npz', allow_pickle=False) as data:
        xs=data['xs']; f=data['F']; error=data['base_error_turns']; tolerance=data['tolerance_turns']
        coefficients=data['coeff_turns']; lines=data['rotation_lines']
    assert f.shape == (len(xs),33) and len(error) == len(tolerance) == len(xs)
    text=(root/'source.kmx').read_text()
    original=km.Circuit(text); stats=original.operation_statistics()
    assert original.num_qubits == 36 and int(stats.num_toffoli_like) == 1559
    baseline=float(np.min(tolerance-np.abs(error)))
    assert baseline > 0
    output=root/'fit';output.mkdir(exist_ok=False)
    report=dict(status='running', source_sha256=NEW,
        feature_file_sha256=basis['new_feature_file_sha256'], input_count=len(xs),
        baseline_sampled_slack_turns=baseline, planned_cases=34, trials=[],
        scope='Selected-input fixed-HMR0 numerical feature LP. Infeasibility is not an exact certificate; feasible proposals need full-domain and native validation.')

    def save():
        temporary=output/'summary.json.tmp'
        temporary.write_text(json.dumps(report,indent=2)+'\n')
        temporary.replace(output/'summary.json')

    save()
    for dropped in [()] + [(int(index),) for index in np.argsort(np.abs(coefficients))]:
        delta,row=fit(f,error,tolerance,coefficients,dropped,bound=None)
        label='control' if not dropped else f'drop_{dropped[0]}'
        row.update(name=label,dropped_rotation_indices=list(dropped))
        row['solver_supplied_rows_status']=row.pop('status')
        if 'min_slack_turns' in row:
            row['minimum_sampled_slack_turns']=row.pop('min_slack_turns')
        for iteration in row.get('iterations',[]):
            if 'full_domain_slack_units' in iteration:
                iteration['supplied_rows_slack_units']=iteration.pop('full_domain_slack_units')
            if 'worst_x' in iteration:
                index=iteration.pop('worst_x')-1
                iteration.update(worst_sample_row_1based=index+1,worst_input_x=int(xs[index]))
        if delta is not None:
            changed=km.Circuit(candidate_text(text,lines,delta,dropped))
            new_stats=changed.operation_statistics()
            rotations=int(new_stats.num_z_pow(min_clifford_hierarchy_level=4))
            t_change=int(new_stats.num_t_like)-int(stats.num_t_like)
            gain=rotation_cost(33,baseline)-rotation_cost(rotations,row['minimum_sampled_slack_turns'])-t_change
            assert changed.num_qubits==36 and int(new_stats.num_toffoli_like)==1559
            row.update(parsed_rotations=rotations,static_t_count_change=t_change,
                predicted_sampled_t_gain=gain,max_coefficient_change_turns=float(np.max(np.abs(delta*UNIT))))
            if gain>1:
                path=output/f'{label}.kmb';changed.to_file(path,format='kmb')
                np.save(output/f'{label}_delta.npy',delta)
                row.update(candidate_file=path.name,candidate_sha256=sha(path),native_verified=False)
        report['trials'].append(row);save()
        print(json.dumps({key:value for key,value in row.items() if key!='iterations'}),flush=True)
    report['status']='complete';save()


if __name__=='__main__':main()
