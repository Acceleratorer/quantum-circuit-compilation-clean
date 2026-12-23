"""Necessary numerical span gate for a fixed Chemistry dyad dictionary."""
import hashlib
import json
from pathlib import Path
import sys
import time

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'exp-289'))
from covariance import packed_rows, factors, BASELINE_SHA, TARGET_SHA

SOURCE_SHA = 'cf9c82a8f22ce9da57d72963d508ad599467cfd3d6ac23824e07146b2470263b'


def span_gate(dictionary, target):
    q, singular, _ = np.linalg.svd(dictionary, full_matrices=False)
    # Retain every numerical singular direction; an uncertain rank aborts.
    assert singular[-1] > singular[0] * 1e-10, 'Dictionary rank needs a separate audit'
    np.testing.assert_allclose(q.T @ q, np.eye(q.shape[1]), atol=1e-11)
    reconstruction_error = float(np.linalg.norm(dictionary - q @ (q.T @ dictionary)))
    assert reconstruction_error < 1e-9 * max(1., np.linalg.norm(dictionary))
    optimal = q @ (q.T @ target @ q) @ q.T
    residual = target - optimal
    projected_residual = float(np.linalg.norm(q.T @ residual @ q))
    assert projected_residual < 1e-9 * max(1., np.linalg.norm(target))
    return dict(relaxed_span_floor_Ha=float(np.linalg.norm(residual)),
                smallest_singular=float(singular[-1]), largest_singular=float(singular[0]),
                dictionary_rank=len(singular), dictionary_reconstruction_error=reconstruction_error,
                projected_residual_norm=projected_residual)


def main():
    root = Path('tmp/exp290')
    assert not root.exists(), 'Fresh output only'
    root.mkdir()
    started = time.perf_counter()
    source = Path('tmp/exp289/best_body.npz')
    baseline = Path('tmp/exp258/inputs/submission.npz')
    assert hashlib.sha256(source.read_bytes()).hexdigest() == SOURCE_SHA
    assert hashlib.sha256(baseline.read_bytes()).hexdigest() == BASELINE_SHA
    with np.load(source) as z:
        body = dict(z)
    with np.load(baseline) as z:
        parent = dict(z)
    sys.path.insert(0, 'tmp/competition_data_refresh/verifiers/dfthcsos')
    import verify
    from scoreinfra.dfthc_math import reconstruct_u_vectors as decode
    inputs = verify.load_inputs(parent)
    i, j = np.tril_indices(76)
    scale = np.where(i == j, 1., np.sqrt(2.))
    target = inputs.ref['tei'][i[:, None], j[:, None], i, j] * scale[:, None] * scale
    shift = np.outer(inputs.S[i, j] * scale, i == j)
    target += (shift + shift.T) / 2
    assert hashlib.sha256(target.astype('<f8').tobytes()).hexdigest() == TARGET_SHA
    vectors = decode(body['angle_words'] / 64, body['tree_edges'])
    np.testing.assert_array_equal(vectors.reshape(body['U'].shape), body['U'])
    dictionary = packed_rows(vectors)
    x = factors(dictionary, body['W']).transpose(1, 0, 2).reshape(len(target), -1)
    actual = float(np.linalg.norm(x @ x.T - target))
    assert abs(actual - .15909263830699935) < 2e-10
    report = span_gate(dictionary.T, target)
    assert report['relaxed_span_floor_Ha'] <= actual + 1e-9
    assert hashlib.sha256(source.read_bytes()).hexdigest() == SOURCE_SHA
    report.update(source_body_sha256=SOURCE_SHA, fixed_baseline_sha256=BASELINE_SHA,
                  target_pair_tensor_sha256=TARGET_SHA, actual_error2_Ha=actual,
                  excludes_fixed_dictionary_numerically=report['relaxed_span_floor_Ha'] > .02 + 1e-8,
                  elapsed_seconds=time.perf_counter() - started, source_unchanged=True,
                  scope='Floating-point necessary span gate only; grouping, PSD and rank relaxed. '
                        'No exclusion of other angle dictionaries, no formal proof, fit or compile.')
    (root / 'summary.json').write_text(json.dumps(report, indent=2) + '\n')
    print(json.dumps(report), flush=True)


if __name__ == '__main__':
    main()
