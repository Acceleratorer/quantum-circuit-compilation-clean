"""One Chemistry B126 group-assignment screen; no fitting or compilation."""
from pathlib import Path
import hashlib
import io
import json
import sys
import time
import zipfile
import numpy as np
from scipy.linalg import solve_triangular
from scipy.optimize import linear_sum_assignment

sys.path.insert(0, str(Path(__file__).parents[1] / 'exp-264'))
from prune import deletion_gains, select

SOURCE_SHA = '06e259ba9cfda30b26905149977e8ab8e0bf294247a00de488081d7c73e69e30'


def capacities(bases):
    return np.array([[sum((76 + g * bases + b) % 16 == r for b in range(bases))
                      for r in range(16)] for g in range(9)])


def assignment_costs(gains, bases=126):
    old, new = capacities(127), capacities(bases)
    costs = np.zeros((9, 9))
    duplicates = np.zeros((9, 9), dtype=int)
    for source in range(9):
        for target in range(9):
            duplicates[source, target] = np.maximum(new[target] - old[source], 0).sum()
            for residue in range(16):
                pool = [127 * source + b for b in range(127)
                        if (76 + 127 * source + b) % 16 == residue]
                remove = max(0, len(pool) - new[target, residue])
                costs[source, target] += np.sort(gains[pool])[:remove].sum()
    # Integer duplicate count dominates the sum of all possible initial gains.
    penalty = 10 * np.abs(costs).max() + 1
    sources, targets = linear_sum_assignment(costs + penalty * duplicates)
    permutation = np.empty(9, dtype=int)
    permutation[targets] = sources
    return permutation, costs, duplicates, penalty


def make_mapping(selected, permutation, weights, bases=126):
    selected = set(map(int, selected))
    mapping = np.empty((9, bases), dtype=int)
    for target, source in enumerate(permutation):
        for residue in range(16):
            slots = [b for b in range(bases) if (76 + target * bases + b) % 16 == residue]
            leaves = [127 * source + b for b in range(127)
                      if 127 * source + b in selected and (76 + 127 * source + b) % 16 == residue]
            assert leaves or not slots
            while len(leaves) < len(slots):
                leaves.append(max(leaves, key=lambda k: float(np.linalg.norm(weights[source, k % 127]))))
            assert len(leaves) == len(slots)
            mapping[target, slots] = sorted(leaves)
    assert np.all((76 + mapping.ravel()) % 16 == np.arange(76, 76 + 9 * bases) % 16)
    assert np.all(mapping // 127 == permutation[:, None])
    return mapping


def run():
    root = Path('tmp/exp268')
    assert not (root / 'summary.json').exists(), 'Use a fresh experiment output'
    root.mkdir(parents=True, exist_ok=True)
    started = time.perf_counter()
    verifier_dir = 'tmp/competition_data_refresh/verifiers/dfthcsos'
    sys.path.insert(0, verifier_dir)
    import verify
    from scoreinfra.dfthc_math import reconstruct_u_vectors
    with zipfile.ZipFile('tmp/exp258/submission.zip') as archive:
        raw = archive.read('dfthcsos/submission.npz')
    sha = hashlib.sha256(raw).hexdigest()
    assert sha == SOURCE_SHA
    p = dict(np.load(io.BytesIO(raw)))
    inputs = verify.load_inputs(p)
    vec = reconstruct_u_vectors(p['angle_words'] / 64, p['tree_edges'])[76:]
    i, j = np.tril_indices(76)
    scale = np.where(i == j, 1., np.sqrt(2.))
    leaves = vec[:, i] * vec[:, j] * scale
    target = inputs.ref['tei'][i[:, None], j[:, None], i, j] * scale[:, None] * scale
    shift = np.outer(inputs.S[i, j] * scale, i == j)
    target += (shift + shift.T) / 2
    q, r = np.linalg.qr(leaves.T, mode='reduced')
    singular = np.linalg.svd(r, compute_uv=False)
    assert singular[-1] > singular[0] * 1e-10
    a = q.T @ target @ q
    outside = float(np.linalg.norm(target - q @ a @ q.T) ** 2)
    y = solve_triangular(r.T, np.eye(len(r)), lower=True)
    gains = deletion_gains(y, a @ y)
    permutation, costs, duplicates, penalty = assignment_costs(gains)
    setup_seconds = time.perf_counter() - started
    print(json.dumps(dict(stage='assignment', setup_seconds=setup_seconds,
                          target_to_source_groups=permutation.tolist(),
                          duplicate_slots=int(duplicates[permutation, np.arange(9)].sum()),
                          initial_additive_gain=float(costs[permutation, np.arange(9)].sum()))), flush=True)
    desired = np.empty((9, 16), dtype=int)
    for target_group, source_group in enumerate(permutation): desired[source_group] = capacities(126)[target_group]
    pools = np.array([g * 16 + (76 + 127 * g + b) % 16 for g in range(9) for b in range(127)])
    before = time.perf_counter()
    selected, row = select(r, a, outside, pools, desired.ravel())
    screen_seconds = time.perf_counter() - before
    mapping = make_mapping(selected, permutation, p['W'])
    # A mapping table is an audit artifact, not a valid Chemistry submission.
    np.savez(root / 'b126_mapping.npz', mapping=mapping, selected_unique=selected,
             target_to_source_groups=permutation)
    row.update(source_npz_sha256=sha, bases=126, target_to_source_groups=permutation.tolist(),
               unique_leaves=len(selected), duplicate_slots=1134-len(selected),
               source_condition_number=float(singular[0] / singular[-1]),
               source_floor_Ha=float(np.sqrt(outside)), floor_passes_20mHa=row['independently_projected_floor'] <= .02,
               initial_additive_cost_matrix=costs.tolist(), pair_duplicate_counts=duplicates.tolist(),
               duplicate_priority_penalty=penalty,
               identity_assignment_additive_gain=float(np.trace(costs)),
               selected_assignment_additive_gain=float(costs[permutation, np.arange(9)].sum()),
               setup_seconds=setup_seconds, exact_screen_seconds=screen_seconds,
               elapsed_seconds=time.perf_counter()-started,
               scope='One assignment heuristic and numerical unconstrained tensor-span floor; no W fit, compile or candidate score',
               residue_contract='(76+source_leaf_id)%16 == target_global_row_address%16')
    (root / 'summary.json').write_text(json.dumps(row, indent=2) + '\n')
    print(json.dumps({k:v for k,v in row.items() if k not in {'steps','initial_additive_cost_matrix','pair_duplicate_counts'}}, indent=2))


if __name__ == '__main__': run()
