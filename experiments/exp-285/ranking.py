"""Compare exact-grid proposal priorities on one frozen Chemistry checkpoint."""
import hashlib
import json
from pathlib import Path
import sys
import time

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'exp-282'))
from grid import exact_changes, factors, packed_rows, BASELINE_SHA

SOURCE_SHA = '0fe26d7b732efec46a07c5456931e7495833852886d3208ed4a9142a77d77d5e'
TARGET_SHA = 'ebf93a164b67d5e2aed426c0302c9cedb0a7ccb785c394e71d2cf0653ab9814e'


def priorities(residual, b, d, gamma, res_b):
    """Cheap exact norm term plus bounded residual curvature, proposal by proposal."""
    dd = np.sum(d * d, axis=0)
    bd = np.sum(b * d, axis=0)
    bb = np.sum(b * b, axis=0)
    linear = 4 * np.sum(d * res_b, axis=0)
    norm_term = 2 * bb * dd + 2 * bd * bd + 4 * gamma * bd * dd + gamma * gamma * dd * dd
    approximate = linear + norm_term
    radius = 2 * gamma * np.linalg.norm(residual) * dd
    return linear, approximate, approximate - radius, approximate + radius


def main():
    output = Path('tmp/exp285')
    assert not output.exists(), 'Use a fresh output directory'
    output.mkdir(parents=True)
    started = time.perf_counter()
    source = Path('tmp/exp284/best_body.npz')
    baseline = Path('tmp/exp258/inputs/submission.npz')
    assert hashlib.sha256(source.read_bytes()).hexdigest() == SOURCE_SHA
    assert hashlib.sha256(baseline.read_bytes()).hexdigest() == BASELINE_SHA
    with np.load(source) as z:
        body = {k: z[k] for k in z.files}
    with np.load(baseline) as z:
        parent = {k: z[k] for k in z.files}
    sys.path.insert(0, 'tmp/competition_data_refresh/verifiers/dfthcsos')
    import verify
    from scoreinfra.dfthc_math import reconstruct_u_vectors
    inputs = verify.load_inputs(parent)
    i, j = np.tril_indices(76)
    scale = np.where(i == j, 1., np.sqrt(2.))
    target = inputs.ref['tei'][i[:, None], j[:, None], i, j] * scale[:, None] * scale
    shift = np.outer(inputs.S[i, j] * scale, i == j)
    target += (shift + shift.T) / 2
    assert hashlib.sha256(target.astype('<f8').tobytes()).hexdigest() == TARGET_SHA
    words, weights = body['angle_words'], body['W']
    vectors = reconstruct_u_vectors(words / 64, body['tree_edges'])
    dictionary = packed_rows(vectors)
    x = factors(dictionary, weights)
    flat = x.transpose(1, 0, 2).reshape(2926, -1)
    residual = flat @ flat.T - target
    initial = float(np.linalg.norm(residual))
    assert abs(initial - .183344223119) < 2e-10
    coordinates = np.random.default_rng(285).choice(words.size, size=512, replace=False)
    rows, cols = coordinates // 75, coordinates % 75
    unique, inverse = np.unique(rows, return_inverse=True)
    b_unique = np.empty((2926, len(unique)))
    gamma_unique = np.empty(len(unique))
    for g in np.unique(unique // 63):
        selection = np.flatnonzero(unique // 63 == g)
        w = weights[g, unique[selection] % 63]
        b_unique[:, selection] = x[g] @ w.T
        gamma_unique[selection] = np.sum(w * w, axis=1)
    res_b_unique = residual @ b_unique
    proposed = np.repeat(words[rows], 2, axis=0)
    changed_cols = np.repeat(cols, 2)
    directions = np.tile([-1, 1], len(coordinates))
    proposed[np.arange(1024), changed_cols] = (proposed[np.arange(1024), changed_cols] + directions) % 128
    d = (packed_rows(reconstruct_u_vectors(proposed / 64, body['tree_edges'])) - np.repeat(dictionary[rows], 2, axis=0)).T
    where = np.repeat(inverse, 2)
    b, gamma, res_b = b_unique[:, where], gamma_unique[where], res_b_unique[:, where]
    tick = time.perf_counter()
    linear, approximate, lower, upper = priorities(residual, b, d, gamma, res_b)
    priorities_seconds = time.perf_counter() - tick
    tick = time.perf_counter()
    exact = exact_changes(residual, b, d, gamma, res_b)
    exact_seconds = time.perf_counter() - tick
    assert np.all(exact >= lower - 1e-11) and np.all(exact <= upper + 1e-11)
    best = int(np.argmin(exact))
    selections = []
    for name, priority in [('linear', linear), ('linear_plus_exact_norm', approximate), ('curvature_lower_bound', lower)]:
        ids = np.argsort(priority, kind='stable')[:128]
        winner = int(ids[np.argmin(exact[ids])])
        selections.append(dict(priority=name, exact_budget=128, captures_global_best=bool(best in ids),
                               best_exact_squared_error_change=float(exact[winner]),
                               negative_proposals_captured=int(np.count_nonzero(exact[ids] < -1e-13)),
                               best_proposal_index=winner,
                               predicted_error_after_best_move_Ha=float(np.sqrt(initial * initial + exact[winner]))))
    assert hashlib.sha256(source.read_bytes()).hexdigest() == SOURCE_SHA
    np.savez(output / 'proposals.npz', coordinates=coordinates, exact_changes=exact,
             linear=linear, approximate=approximate, lower=lower, upper=upper)
    report = dict(source_body_sha256=SOURCE_SHA, fixed_baseline_sha256=BASELINE_SHA,
                  target_pair_tensor_sha256=TARGET_SHA, initial_error2_Ha=initial,
                  sampled_coordinates=512, integer_proposals=1024, seed=285,
                  global_best_squared_error_change=float(exact[best]),
                  all_negative_proposals=int(np.count_nonzero(exact < -1e-13)), selections=selections,
                  priority_seconds=priorities_seconds, all_exact_seconds=exact_seconds,
                  total_seconds=time.perf_counter() - started, source_unchanged=True,
                  scope='One frozen-state proposal-ranking comparison; no accepted move, refit, metrics or score')
    (output / 'summary.json').write_text(json.dumps(report, indent=2) + '\n')
    print(json.dumps(report, indent=2))


if __name__ == '__main__':
    main()
