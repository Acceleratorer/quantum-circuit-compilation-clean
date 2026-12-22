"""Bounded rank-constrained block covariance refit on the frozen exp-286 grid."""
import hashlib
import json
from pathlib import Path
import sys
import time

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'exp-282'))
from grid import packed_rows, factors, BASELINE_SHA

SOURCE_SHA = '46b26fea566fea5f6f29c550bcdb6fc6cbe921e879c800d1c82b24df553cf0d7'
TARGET_SHA = 'ebf93a164b67d5e2aed426c0302c9cedb0a7ccb785c394e71d2cf0653ab9814e'


def coordinates(dictionaries, weights, target):
    groups, bases, copies = weights.shape
    q = np.zeros((groups, len(target), bases))
    cov = np.zeros((groups, bases, bases))
    inverse, ranks, conditions = [], [], []
    for g, dictionary in enumerate(dictionaries):
        u, s, vt = np.linalg.svd(dictionary, full_matrices=False)
        rank = int(np.count_nonzero(s > s[0] * 1e-12))
        assert rank > 0
        q[g, :, :rank] = u[:, :rank]
        transform = s[:rank, None] * vt[:rank]
        f = transform @ weights[g]
        cov[g, :rank, :rank] = f @ f.T
        inverse.append(vt[:rank].T / s[:rank])
        ranks.append(rank)
        conditions.append(float(s[0] / s[rank - 1]))
        np.testing.assert_allclose(u[:, :rank] @ transform, dictionary, atol=1e-11, rtol=1e-10)
    flat = q.transpose(1, 0, 2).reshape(len(target), groups * bases)
    gram = (flat.T @ flat).reshape(groups, bases, groups, bases).transpose(0, 2, 1, 3).copy()
    projected = (flat.T @ target).reshape(groups, bases, len(target))
    rhs = projected @ q
    return q, gram, rhs, cov, inverse, ranks, conditions


def block_update(cov, gram, rhs, ranks, copies, group):
    transformed = (gram[group] @ cov) @ gram[group].transpose(0, 2, 1)
    local = rhs[group] - transformed.sum(axis=0) + transformed[group]
    rank = ranks[group]
    local = (local[:rank, :rank] + local[:rank, :rank].T) / 2
    values, vectors = np.linalg.eigh(local)
    count = min(copies, rank)
    f = vectors[:, -count:] * np.sqrt(np.maximum(values[-count:], 0))
    updated = np.zeros_like(cov[group])
    updated[:rank, :rank] = f @ f.T
    cov[group] = updated
    return local


def recover(cov, inverse, ranks, copies):
    weights = np.zeros((len(cov), inverse[0].shape[0], copies))
    for g, rank in enumerate(ranks):
        values, vectors = np.linalg.eigh((cov[g, :rank, :rank] + cov[g, :rank, :rank].T) / 2)
        count = min(copies, rank)
        f = vectors[:, -count:] * np.sqrt(np.maximum(values[-count:], 0))
        weights[g, :, -count:] = inverse[g] @ f
    return weights


def expanded_error2(cov, gram, rhs, target_norm2):
    transformed = ((gram @ cov[None]) @ gram.transpose(0, 1, 3, 2)).sum(axis=1)
    return float(target_norm2 + np.einsum('gij,gji->', cov, transformed) - 2 * np.einsum('gij,gji->', cov, rhs))


def main():
    root = Path('tmp/exp289')
    assert not root.exists(), 'Use a fresh output directory'
    root.mkdir(parents=True)
    started = time.perf_counter()
    source = Path('tmp/exp286/best_body.npz')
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
    inp = verify.load_inputs(parent)
    i, j = np.tril_indices(76)
    scale = np.where(i == j, 1., np.sqrt(2.))
    target = inp.ref['tei'][i[:, None], j[:, None], i, j] * scale[:, None] * scale
    shift = np.outer(inp.S[i, j] * scale, i == j)
    target += (shift + shift.T) / 2
    assert hashlib.sha256(target.astype('<f8').tobytes()).hexdigest() == TARGET_SHA
    vectors = reconstruct_u_vectors(body['angle_words'] / 64, body['tree_edges'])
    np.testing.assert_array_equal(vectors.reshape(body['U'].shape), body['U'])
    dictionary = packed_rows(vectors)
    weights = body['W']
    assert weights.shape == (22, 63, 19)

    def direct(w):
        x = factors(dictionary, w).transpose(1, 0, 2).reshape(2926, -1)
        return float(np.linalg.norm(x @ x.T - target))

    initial = direct(weights)
    assert abs(initial - .16024443474151925) < 2e-10
    group_dicts = [dictionary[g * 63:(g + 1) * 63].T for g in range(22)]
    q, gram, rhs, cov, inverses, ranks, conditions = coordinates(group_dicts, weights, target)
    target_norm2 = float(np.sum(target * target))
    setup = time.perf_counter() - started
    print(json.dumps(dict(stage='setup', initial_error2_Ha=initial, setup_seconds=setup,
                          dictionary_ranks=ranks, maximum_condition=max(conditions))), flush=True)
    best_error, best_weights = initial, weights.copy()
    history = []
    previous_direct = initial
    timer = time.perf_counter()
    last_sweep = .1
    completed = 0
    reason = 'sweep_limit'
    for sweep in range(1, 101):
        if time.perf_counter() - timer >= 60 - max(2., 2 * last_sweep):
            reason = 'time_limit'
            break
        tick = time.perf_counter()
        for g in range(22):
            block_update(cov, gram, rhs, ranks, 19, g)
        completed = sweep
        if sweep == 1 or sweep % 10 == 0:
            candidate = recover(cov, inverses, ranks, 19)
            error = direct(candidate)
            assert error <= previous_direct + 1e-9, 'Direct block objective increased'
            previous_direct = error
            if error < best_error:
                best_error, best_weights = error, candidate.copy()
                saved = dict(body, W=best_weights)
                np.savez(root / 'best_body.npz', **saved)
            row = dict(sweep=sweep, direct_error2_Ha=error,
                       expanded_error2_Ha=float(np.sqrt(max(0., expanded_error2(cov, gram, rhs, target_norm2)))),
                       phase_seconds=time.perf_counter() - timer)
            history.append(row)
            print(json.dumps(row), flush=True)
        last_sweep = time.perf_counter() - tick
    candidate = recover(cov, inverses, ranks, 19)
    terminal = direct(candidate)
    assert terminal <= previous_direct + 1e-9
    if terminal < best_error:
        best_error, best_weights = terminal, candidate
    result = dict(body, W=best_weights)
    np.savez(root / 'best_body.npz', **result)
    for key in ('angle_words', 'U', 'tree_edges'):
        np.testing.assert_array_equal(result[key], body[key])
    assert hashlib.sha256(source.read_bytes()).hexdigest() == SOURCE_SHA
    final_vectors = reconstruct_u_vectors(result['angle_words'] / 64, result['tree_edges'])
    final_x = factors(packed_rows(final_vectors), result['W']).transpose(1, 0, 2).reshape(2926, -1)
    checked = float(np.linalg.norm(final_x @ final_x.T - target))
    np.testing.assert_allclose(checked, best_error, atol=2e-9, rtol=2e-8)
    report = dict(source_body_sha256=SOURCE_SHA, fixed_baseline_sha256=BASELINE_SHA,
                  target_pair_tensor_sha256=TARGET_SHA, initial_error2_Ha=initial,
                  final_direct_error2_Ha=checked, output_body_sha256=hashlib.sha256((root / 'best_body.npz').read_bytes()).hexdigest(),
                  sweeps=completed, max_sweeps=100, phase_cap_seconds=60, reason=reason,
                  setup_seconds=setup, phase_seconds=time.perf_counter() - timer,
                  total_seconds=time.perf_counter() - started, ranks=ranks, conditions=conditions,
                  history=history, words_U_tree_fixed=True, source_unchanged=True,
                  two_body_gate_pass=checked <= .02,
                  scope='Fixed-grid rank19 PSD block refit, extending exp228 covariance method; no offsets, one-body, normalization, score or compile')
    (root / 'summary.json').write_text(json.dumps(report, indent=2) + '\n')
    print(json.dumps({k: v for k, v in report.items() if k not in ('history', 'conditions')}), flush=True)


if __name__ == '__main__':
    main()
