"""Official Chemistry coefficient evaluation with identical verified loaders."""
from dataclasses import replace
import json
import math
from pathlib import Path
import sys

import kickmix as km
import numpy as np

from extract_chemistry import BASE_NPZ, sha

VERIFIER = '0775be7a528922367caebe9e4d051d6199811f1aefeaa4b793eaaa4621b8ec9d'


def main():
    root = Path('tmp/exp320')
    inventory = json.loads((root/'inventory.json').read_text())
    assert inventory['status'] == 'complete'
    original = Path('tmp/exp258/inputs/submission.npz')
    assert sha(original) == BASE_NPZ
    sys.path.insert(0, 'tmp/competition_data_refresh/verifiers/dfthcsos')
    import verify
    assert sha(Path(verify.__file__)) == VERIFIER
    receipt = json.loads(Path('tmp/github_publish/evals/2026-12-21-exp258/chemistry_local_full.json').read_text())
    assert receipt['status'] == 'PASS' and receipt['verified_shots'] == 78016
    baseline = verify.load_inputs(original)
    with np.load(original, allow_pickle=False) as data:
        words = data['angle_words']; edges = data['tree_edges']; vectors = data['U']
    baseline_metrics = verify.evaluate_words(baseline, words, edges, 7)
    baseline_cost = verify.score_from_metrics(baseline_metrics, receipt['resources'])
    assert verify.passes_accuracy(baseline_metrics)
    assert math.isclose(baseline_cost, receipt['score'], rel_tol=1e-12)
    current_source = next(row for row in inventory['sources'] if row['label'] == 'current')
    assert current_source['all_loaders_match_retained']
    retained = []
    for row in current_source['loaders']:
        path = root/'current'/f"angle_k_{row['slot']}.kmb"
        assert sha(path) == row['sha256']
        retained.append(km.Circuit.from_file(path, format='kmb'))
    report = dict(status='running', verifier_sha256=VERIFIER, baseline_npz_sha256=BASE_NPZ,
        reproduced_retained_cost=baseline_cost, inherited_native_shots=78016,
        loader_simulation_repeated=False, sources=[],
        scope='Official new coefficient calculations with exact retained loader bytes, words, tree and shapes. Changed source loaders are not adopted or assigned the retained native receipt.')
    for row in inventory['sources']:
        path = root/row['label']/'submission.npz'
        assert sha(path) == row['npz_sha256']
        with np.load(path, allow_pickle=False) as data:
            assert np.array_equal(data['angle_words'], words)
            assert np.array_equal(data['tree_edges'], edges)
            assert np.array_equal(data['U'], vectors)
        params = verify.load_factorization(path)
        params.update(verify.load_fixed_shifts())
        w, W, S, beta = verify.native_inputs(params)
        assert w.shape == baseline.w.shape and W.shape == baseline.W.shape
        assert np.array_equal(S, baseline.S) and beta == baseline.beta_1
        inputs = replace(baseline, factorization_file=path, params=params,
                         w=w, W=W, S=S, beta_1=beta)
        metrics = verify.evaluate_words(inputs, words, edges, 7)
        resources = verify.resource_costs(inputs, retained, 7, receipt['resources']['angles_toffoli'])
        assert resources == receipt['resources']
        cost = verify.score_from_metrics(metrics, resources)
        result = dict(label=row['label'], npz_sha256=row['npz_sha256'],
            metrics=metrics, passes_accuracy=bool(verify.passes_accuracy(metrics)),
            rejection_reason=verify.rejection_reason(metrics, resources),
            chemistry_cost_with_retained_loaders=cost if math.isfinite(cost) else None,
            source_loaders_match_retained=row['all_loaders_match_retained'],
            retained_loader_resources_exact=True)
        report['sources'].append(result)
        (root/'coefficients.json').write_text(json.dumps(report, indent=2)+'\n')
        print(json.dumps(result), flush=True)
    current_cost = next(row['chemistry_cost_with_retained_loaders']
                        for row in report['sources'] if row['label'] == 'current')
    for row in report['sources']:
        value = row['chemistry_cost_with_retained_loaders']
        row['cost_reduction_vs_current'] = current_cost-value if value is not None else None
    report.update(status='complete', current_cost=current_cost)
    (root/'coefficients.json').write_text(json.dumps(report, indent=2)+'\n')


if __name__ == '__main__':
    main()
