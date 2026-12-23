"""Compare numerical InvSqrt phase bases before screening a different parent."""
import hashlib
import io
import json
from pathlib import Path
import sys

import kickmix as km
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent/'exp-315'))
from audit_invsqrt import CIRCUIT_SHA, VERIFIER_SHA, sha
sys.path.insert(0, str(HERE.parent/'exp-257'))
from features import official, trace

NEW = '620826329e008b34f7575aba8609e3729c090c55c1bcde369a64f92026bf0d7b'


def main():
    root = Path('tmp/exp321')
    root.mkdir(exist_ok=False)
    old_full = Path('tmp/exp315/full_phase')
    metadata = json.loads((old_full/'summary.json').read_text())
    assert metadata['source_sha256'] == CIRCUIT_SHA
    assert sha(old_full/'features.npz') == metadata['feature_sha256']
    with np.load(old_full/'features.npz', allow_pickle=False) as data:
        slack = data['tolerance_turns']-np.abs(data['base_error_turns'])
    critical = np.argpartition(slack, 2499)[:2500]+1
    xs = np.unique(np.r_[np.arange(1, 19601), critical, [50071],
        np.random.default_rng(321).integers(1, 3133453, 20000)]).astype(np.uint64)
    verifier_dir = Path('tmp/competition_data_refresh/verifiers/invsqrt')
    assert sha(verifier_dir/'verify_submission_invsqrt.py') == VERIFIER_SHA
    verifier = official(verifier_dir)
    target, tolerance = verifier.reference_values(verifier.ProblemSpecInvSqrt.for_n_p(10), xs)
    tolerance = tolerance.astype(float)*2.**-64
    rows = []
    traced = []
    for label, path, expected in [
        ('current', Path('tmp/exp315/inputs/invsqrt.kmb'), CIRCUIT_SHA),
        ('new', Path('tmp/exp318_team_submission/invsqrt.kmb'), NEW)]:
        assert sha(path) == expected
        circuit = km.Circuit.from_file(path, format='kmb')
        stream = io.BytesIO()
        circuit.to_file(stream, format='kmx')
        text = stream.getvalue().decode()
        result = trace(text, xs)
        assert result['F'].shape == (len(xs), 33)
        with np.errstate(over='ignore'):
            error = (result['phase']-target).view(np.int64).astype(float)*2.**-64
        assert np.all(np.abs(error) <= tolerance)
        signatures = [hashlib.sha256(result['F'][:,i].tobytes()).hexdigest() for i in range(33)]
        traced.append(result)
        rows.append(dict(label=label, source_sha256=expected, feature_signatures=signatures,
                         sampled_margin_turns=float(np.min(tolerance-np.abs(error)))))
        if label == 'new':
            (root/'source.kmx').write_text(text)
            np.savez_compressed(root/'features.npz', xs=xs, F=result['F'],
                base_error_turns=error, tolerance_turns=tolerance,
                coeff_turns=result['coeff_turns'], rotation_lines=result['rotation_lines'])
    report = dict(status='complete', input_count=len(xs), sample_seed=321,
        old_low_slack_inputs_added=2500, sample_x_sha256=hashlib.sha256(xs.tobytes()).hexdigest(),
        old_feature_file_sha256=metadata['feature_sha256'], verifier_sha256=VERIFIER_SHA,
        new_feature_file_sha256=sha(root/'features.npz'), new_kmx_sha256=sha(root/'source.kmx'),
        same_ordered_features=rows[0]['feature_signatures']==rows[1]['feature_signatures'],
        same_feature_multiset=sorted(rows[0]['feature_signatures'])==sorted(rows[1]['feature_signatures']),
        same_sampled_phase=bool(np.array_equal(traced[0]['phase'], traced[1]['phase'])), sources=rows,
        scope='Selected input rows, HMR0 only; feature equality here is not a whole-domain equivalence proof.')
    (root/'basis.json').write_text(json.dumps(report, indent=2)+'\n')
    print(json.dumps({key:value for key,value in report.items() if key!='sources'}), flush=True)


if __name__ == '__main__':
    main()
