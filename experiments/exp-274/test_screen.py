"""Check exact single-leaf formula and measured Chemistry mapping/projection contracts."""
import hashlib
import io
import json
from pathlib import Path
import zipfile
import numpy as np
from scipy.optimize import linear_sum_assignment
from screen import check_formula


def main():
    print(check_formula())
    root=Path('tmp/exp274'); report=json.loads((root/'summary.json').read_text())
    a=np.load(root/'mapping.npz'); warm=np.load(root/'warmstart.npz')
    mapping=a['mapping']; permutation=a['target_to_source_groups']; gains=a['initial_increments']
    costs=np.asarray(report['initial_assignment_costs'])
    rows,cols=linear_sum_assignment(costs)
    np.testing.assert_allclose(costs[permutation,np.arange(9)].sum(),costs[rows,cols].sum())
    np.testing.assert_allclose(gains[a['removed']].sum(),report['initial_additive_increment'])
    assert np.all(mapping//127 == permutation[:,None])
    assert np.all((76+mapping.ravel())%16 == np.arange(76,1210)%16)
    assert set(mapping.ravel()) == set(a['selected_unique'])
    assert len(np.unique(mapping)) == report['unique_leaves']
    assert mapping.size-len(np.unique(mapping)) == report['duplicate_slots']
    with zipfile.ZipFile('tmp/exp258/submission.zip') as archive:
        raw=archive.read('dfthcsos/submission.npz')
    assert hashlib.sha256(raw).hexdigest() == report['source_npz_sha256']
    original=dict(np.load(io.BytesIO(raw)))
    assert warm['W'].shape==(9,126,45) and warm['U'].shape==(9,126,76)
    np.testing.assert_array_equal(warm['angle_words'][76:],original['angle_words'][76:][mapping].reshape(-1,75))
    np.testing.assert_array_equal(warm['angle_words'][:76],original['angle_words'][:76])
    np.testing.assert_allclose(warm['H2_I']-warm['W'].sum(axis=1),(original['H2_I']-original['W'].sum(axis=1))[permutation],atol=2e-12,rtol=0)
    assert hashlib.sha256((root/'mapping.npz').read_bytes()).hexdigest()==report['mapping_npz_sha256']
    assert hashlib.sha256((root/'warmstart.npz').read_bytes()).hexdigest()==report['candidate_npz_sha256']
    print('PASS: assignment optimum; additive cost; source hash; group/residue/unique mapping; angle remapping; offsets; output hashes')


if __name__=='__main__':main()
