"""Sampled phase-coefficient opportunity screen for the numerical InvSqrt."""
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
    assert sha(source) == CIRCUIT_SHA
    verifier_dir = Path('tmp/competition_data_refresh/verifiers/invsqrt')
    assert sha(verifier_dir/'verify_submission_invsqrt.py') == VERIFIER_SHA
    output = Path('tmp/exp315/phase_gate')
    output.mkdir(exist_ok=False)
    circuit = km.Circuit.from_file(source, format='kmb')
    stream = io.BytesIO()
    circuit.to_file(stream, format='kmx')
    text = stream.getvalue().decode()
    xs = np.unique(np.r_[np.arange(1, 19601),
        np.random.default_rng(315).integers(1, 3133453, 20000)]).astype(np.uint64)
    features = trace(text, xs)
    verifier = official(verifier_dir)
    target, tolerance = verifier.reference_values(verifier.ProblemSpecInvSqrt.for_n_p(10), xs)
    with np.errstate(over='ignore'):
        error = (features['phase']-target).view(np.int64).astype(float)*2.**-64
    tolerance = tolerance.astype(float)*2.**-64
    assert np.all(np.abs(error) <= tolerance)
    baseline = float(np.min(tolerance-np.abs(error)))
    coefficients = features['coeff_turns']
    report = dict(source_sha256=CIRCUIT_SHA, verifier_sha256=VERIFIER_SHA,
                  sample_seed=315, input_count=len(xs), rotations=len(coefficients),
                  baseline_sampled_slack_turns=baseline, trials=[],
                  scope='Sampled HMR0 phase-feature LP only. Solver domain means only these sampled rows; no whole-input-domain or measurement-history proof. Candidates require independent validation.')
    assert len(coefficients) == 33 and baseline > 0
    tests = [()] + [(int(i),) for i in np.argsort(np.abs(coefficients))[:6]]
    for dropped in tests:
        delta, row = fit(features['F'], error, tolerance, coefficients, dropped, bound=None)
        label = 'control' if not dropped else f'drop_{dropped[0]}'
        row.update(name=label, dropped_rotation_indices=list(dropped),
                   domain=f'{len(xs)} sampled x; all HMR outcomes zero')
        # fit() calls a scan of its supplied rows a full-domain scan. Preserve
        # its status under a qualified key so it cannot imply all legal x.
        row['solver_feature_domain_status'] = row.pop('status')
        for iteration in row.get('iterations', []):
            if 'full_domain_slack_units' in iteration:
                iteration['supplied_rows_slack_units'] = iteration.pop('full_domain_slack_units')
            if 'worst_x' in iteration:
                index = iteration.pop('worst_x')-1
                iteration['worst_sample_row_1based'] = index+1
                iteration['worst_input_x'] = int(xs[index])
        if delta is not None:
            gain = rotation_cost(len(coefficients), baseline)-rotation_cost(
                len(coefficients)-len(dropped), row['min_slack_turns'])
            row.update(predicted_sampled_rotation_t_gain=gain,
                       max_coefficient_change_turns=float(np.max(np.abs(delta*UNIT))))
            if gain > .1:
                changed = km.Circuit(candidate_text(text, features['rotation_lines'], delta, dropped))
                path = output/f'{label}.kmb'
                changed.to_file(path, format='kmb')
                row.update(candidate_file=path.name, candidate_sha256=sha(path),
                           native_verified=False)
        report['trials'].append(row)
        (output/'summary.json').write_text(json.dumps(report, indent=2)+'\n')
        print(json.dumps({k: v for k, v in row.items() if k != 'iterations'}), flush=True)


if __name__ == '__main__':
    main()
