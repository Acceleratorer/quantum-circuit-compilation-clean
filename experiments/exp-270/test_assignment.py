"""Check unpenalized assignment and the resulting source-group/address contract."""
import hashlib
import io
import json
import zipfile
from pathlib import Path
import numpy as np
from scipy.optimize import linear_sum_assignment
from assignment import assignment_costs, capacities, make_mapping


def main():
    gains = np.random.default_rng(270).uniform(0, 1, 1143)
    permutation, costs, duplicates, penalty = assignment_costs(gains)
    rows, cols = linear_sum_assignment(costs)
    assert sorted(permutation) == list(range(9)) and penalty == 0
    np.testing.assert_allclose(costs[permutation, np.arange(9)].sum(), costs[rows, cols].sum())
    selected = []
    direct_cost = 0.
    new = capacities(126)
    for target, source in enumerate(permutation):
        for residue in range(16):
            pool = [127 * source + b for b in range(127)
                    if (76 + 127 * source + b) % 16 == residue]
            order = sorted(pool, key=lambda i: gains[i], reverse=True)
            count = min(len(pool), new[target, residue])
            selected.extend(order[:count])
            direct_cost += sum(gains[i] for i in order[count:])
    np.testing.assert_allclose(direct_cost, costs[permutation, np.arange(9)].sum())
    mapping = make_mapping(selected, permutation, np.ones((9, 127, 45)))
    assert set(mapping.ravel()) == set(selected)
    assert mapping.size - len(selected) == duplicates[permutation, np.arange(9)].sum()
    summary = json.loads(Path('tmp/exp270/summary.json').read_text())
    actual = np.load('tmp/exp270/b126_mapping.npz')
    assert summary['target_to_source_groups'] == [0, 7, 5, 6, 4, 3, 2, 8, 1]
    assert summary['duplicate_slots'] == 5
    mapping = actual['mapping']
    assert mapping.shape == (9, 126)
    assert np.all(mapping // 127 == actual['target_to_source_groups'][:, None])
    assert np.all((76 + mapping.ravel()) % 16 == np.arange(76, 1210) % 16)
    assert set(mapping.ravel()) == set(actual['selected_unique'])
    assert abs(summary['predicted_floor'] - summary['independently_projected_floor']) < 1e-6
    warm = np.load('tmp/exp270/warmstart.npz')
    with zipfile.ZipFile('tmp/exp258/submission.zip') as archive:
        raw = archive.read('dfthcsos/submission.npz')
    assert hashlib.sha256(raw).hexdigest() == summary['source_npz_sha256']
    original = dict(np.load(io.BytesIO(raw)))
    assert warm['W'].shape == (9, 126, 45) and warm['U'].shape == (9, 126, 76)
    assert warm['angle_words'].shape == (1210, 75)
    np.testing.assert_array_equal(warm['angle_words'][76:], original['angle_words'][76:][mapping].reshape(-1, 75))
    np.testing.assert_allclose(warm['H2_I'] - warm['W'].sum(axis=1),
                               (original['H2_I'] - original['W'].sum(axis=1))[actual['target_to_source_groups']], rtol=0, atol=1e-12)
    print('PASS: additive-optimal assignment; direct costs; five duplicates; source group/residue mapping; independent QR floor')


if __name__ == '__main__':
    main()
