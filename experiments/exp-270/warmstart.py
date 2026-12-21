"""One per-group least-squares projection of source X factors; accuracy only."""
from pathlib import Path
import hashlib
import io
import json
import sys
import time
import zipfile
import numpy as np

sys.path.insert(0, 'tmp/competition_data_refresh/verifiers/dfthcsos')
import verify
from scoreinfra.dfthc_math import reconstruct_u_vectors, reconstruct_x


def main():
    root = Path('tmp/exp270')
    assert not (root / 'warmstart.npz').exists(), 'Use a fresh warmstart output'
    started = time.perf_counter()
    report = json.loads((root / 'summary.json').read_text())
    assert report['independently_projected_floor'] <= .02
    with zipfile.ZipFile('tmp/exp258/submission.zip') as archive:
        raw = archive.read('dfthcsos/submission.npz')
    assert hashlib.sha256(raw).hexdigest() == report['source_npz_sha256']
    original = dict(np.load(io.BytesIO(raw)))
    selected = np.load(root / 'b126_mapping.npz')
    mapping = selected['mapping']
    permutation = selected['target_to_source_groups']
    vectors = reconstruct_u_vectors(original['angle_words'] / 64, original['tree_edges'])[76:]
    original_x = reconstruct_x(vectors.reshape(9, 127, 76), original['W'])
    i, j = np.tril_indices(76)
    scale = np.where(i == j, 1., np.sqrt(2.))
    weights = np.zeros((9, 126, 45), dtype=np.float64)
    group_reports = []
    for target, source in enumerate(permutation):
        unique, inverse, counts = np.unique(mapping[target], return_inverse=True, return_counts=True)
        u = vectors[unique]
        u = u / np.linalg.norm(u, axis=1)[:, None]
        dictionary = (u[:, i] * u[:, j] * scale).T
        x = original_x[source][:, i, j].T * scale[:, None]
        coefficients, _, rank, singular = np.linalg.lstsq(dictionary, x, rcond=None)
        assert rank == len(unique)
        weights[target] = coefficients[inverse] / counts[inverse, None]
        group_reports.append(dict(target=int(target), source=int(source), unique=len(unique),
                                  x_projection_residual=float(np.linalg.norm(dictionary @ coefficients - x))))
    words = np.concatenate([original['angle_words'][:76], original['angle_words'][76:][mapping].reshape(-1, 75)])
    candidate = original.copy()
    candidate['angle_words'] = words
    candidate['U'] = reconstruct_u_vectors(words / 64, original['tree_edges'])[76:].reshape(9, 126, 76)
    candidate['W'] = weights
    offset = original['H2_I'] - original['W'].sum(axis=1)
    candidate['H2_I'] = offset[permutation] + weights.sum(axis=1)
    np.testing.assert_allclose(candidate['H2_I'] - weights.sum(axis=1), offset[permutation], rtol=0, atol=1e-12)
    np.testing.assert_allclose(candidate['U'], vectors[mapping], rtol=0, atol=1e-14)
    np.savez(root / 'warmstart.npz', **candidate)
    fit_seconds = time.perf_counter() - started
    metrics = verify.evaluate_words(verify.load_inputs(candidate), words, candidate['tree_edges'], 7)
    report['warmstart'] = dict(method='One least-squares projection of original X factors per group, duplicate coefficients split evenly, native offsets preserved',
                              groups=group_reports, metrics=metrics,
                              passes_official_accuracy=verify.passes_accuracy(metrics),
                              fit_seconds=fit_seconds, accuracy_seconds=time.perf_counter() - started - fit_seconds,
                              scope='Accuracy evaluation only; no loader compilation, resources, native verification, or candidate score')
    report['scope'] = 'One unpenalized assignment screen and one per-group LS warmstart, official accuracy only'
    (root / 'summary.json').write_text(json.dumps(report, indent=2, default=lambda x: x.item()) + '\n')
    print(json.dumps(report['warmstart'], indent=2, default=lambda x: x.item()))


if __name__ == '__main__':
    main()
