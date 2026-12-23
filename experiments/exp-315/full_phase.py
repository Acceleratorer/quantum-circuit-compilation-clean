"""Whole-input-domain fixed-HMR0 phase fit after the sampled opportunity gate."""
import io
import json
from pathlib import Path
import sys

import kickmix as km
import numpy as np

from audit_invsqrt import CIRCUIT_SHA, VERIFIER_SHA, sha

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent/'exp-257'))
from features import official, trace
from fit import UNIT, candidate_text, fit, rotation_cost


def main():
    source = Path('tmp/exp315/inputs/invsqrt.kmb')
    verifier_dir = Path('tmp/competition_data_refresh/verifiers/invsqrt')
    assert sha(source) == CIRCUIT_SHA
    assert sha(verifier_dir/'verify_submission_invsqrt.py') == VERIFIER_SHA
    sampled = json.loads(Path('tmp/exp315/phase_gate/summary.json').read_text())
    assert sampled['source_sha256'] == CIRCUIT_SHA
    # Only these two cases survived the sampled constraint set. A case
    # infeasible on that subset cannot become feasible on its superset.
    assert [r['name'] for r in sampled['trials'] if 'candidate_file' in r] == ['control', 'drop_30']
    root = Path('tmp/exp315/full_phase')
    root.mkdir(exist_ok=False)
    circuit = km.Circuit.from_file(source, format='kmb')
    stream = io.BytesIO()
    circuit.to_file(stream, format='kmx')
    text = stream.getvalue().decode()
    (root/'source.kmx').write_text(text)
    verifier = official(verifier_dir)
    spec = verifier.ProblemSpecInvSqrt.for_n_p(10)
    xs = np.arange(1, spec.max_x+1, dtype=np.uint64)
    print(json.dumps(dict(stage='tracing',inputs=len(xs))), flush=True)
    data = trace(text, xs)
    target, tolerance = verifier.reference_values(spec, xs)
    with np.errstate(over='ignore'):
        error = (data['phase']-target).view(np.int64).astype(float)*2.**-64
    tolerance = tolerance.astype(float)*2.**-64
    assert np.all(np.abs(error) <= tolerance)
    baseline = float(np.min(tolerance-np.abs(error)))
    np.savez_compressed(root/'features.npz', F=data['F'], base_error_turns=error,
        tolerance_turns=tolerance, coeff_turns=data['coeff_turns'], rotation_lines=data['rotation_lines'])
    report = dict(source_sha256=CIRCUIT_SHA, source_kmx_sha256=sha(root/'source.kmx'),
        verifier_sha256=VERIFIER_SHA, feature_sha256=sha(root/'features.npz'),
        input_count=len(xs), baseline_margin_turns=baseline, trials=[],
        scope='All legal x on the fixed HMR0 branch only; numerical feature LP is not a native proof for every measurement history. No submission authorized by this result alone.')
    (root/'summary.json').write_text(json.dumps(report, indent=2)+'\n')
    print(json.dumps(dict(stage='traced',baseline_margin_turns=baseline)), flush=True)
    for dropped in ((), (30,)):
        delta, row = fit(data['F'], error, tolerance, data['coeff_turns'], dropped, bound=None)
        label = 'control' if not dropped else 'drop_30'
        row.update(name=label, dropped_rotation_indices=list(dropped))
        if delta is not None:
            gain = rotation_cost(33, baseline)-rotation_cost(33-len(dropped), row['min_slack_turns'])
            row.update(predicted_rotation_t_gain=gain,
                       max_coefficient_change_turns=float(np.max(np.abs(delta*UNIT))))
            if gain > .1:
                changed = km.Circuit(candidate_text(text, data['rotation_lines'], delta, dropped))
                path = root/f'{label}.kmb'
                changed.to_file(path, format='kmb')
                row.update(candidate_file=path.name, candidate_sha256=sha(path),
                    qubits=changed.num_qubits,
                    static_toffoli=int(changed.operation_statistics().num_toffoli_like),
                    native_verified=False)
        report['trials'].append(row)
        (root/'summary.json').write_text(json.dumps(report, indent=2)+'\n')
        print(json.dumps({k:v for k,v in row.items() if k != 'iterations'}), flush=True)


if __name__ == '__main__':
    main()
