"""Finite Chemistry grouped-factor projection and official accuracy gate only."""
from pathlib import Path
import hashlib
import io
import json
import sys
import time
import zipfile
import numpy as np

SOURCE_SHA = '06e259ba9cfda30b26905149977e8ab8e0bf294247a00de488081d7c73e69e30'


def project(dictionary, weights, mapping, permutation):
    """Project each source group's X; divide each unique row over its copies."""
    result = np.empty((9, mapping.shape[1], weights.shape[2]))
    records = []
    for target, source in enumerate(permutation):
        unique, inverse, counts = np.unique(mapping[target], return_inverse=True, return_counts=True)
        assert np.all(unique // 127 == source)
        original = dictionary[127 * source:127 * (source + 1)].T @ weights[source]
        kept = dictionary[unique].T
        coef, _, rank, singular = np.linalg.lstsq(kept, original, rcond=None)
        assert rank == len(unique)
        result[target] = coef[inverse] / counts[inverse, None]
        np.testing.assert_allclose(dictionary[mapping[target]].T @ result[target], kept @ coef,
                                   atol=2e-12, rtol=2e-12)
        records.append(dict(target_group=target, source_group=int(source), unique_vectors=len(unique),
                            copies=int(mapping.shape[1]-len(unique)),
                            group_X_projection_residual=float(np.linalg.norm(original-kept @ coef)),
                            selected_condition_number=float(singular[0]/singular[-1])))
    return result, records


def run():
    root = Path('tmp/exp269')
    assert not (root/'summary.json').exists(), 'Use fresh output summary'
    root.mkdir(parents=True, exist_ok=True)
    started = time.perf_counter()
    sys.path.insert(0, 'tmp/competition_data_refresh/verifiers/dfthcsos')
    import verify
    from scoreinfra.dfthc_math import reconstruct_u_vectors
    mapping_path = Path('tmp/exp268/b126_mapping.npz')
    screen = json.loads(Path('tmp/exp268/summary.json').read_text())
    assert screen['source_npz_sha256'] == SOURCE_SHA and screen['floor_passes_20mHa']
    with zipfile.ZipFile('tmp/exp258/submission.zip') as archive:
        raw = archive.read('dfthcsos/submission.npz')
    assert hashlib.sha256(raw).hexdigest() == SOURCE_SHA
    p = dict(np.load(io.BytesIO(raw)))
    with np.load(mapping_path) as archive:
        mapping = archive['mapping']; permutation = archive['target_to_source_groups']
    assert np.all(mapping//127 == permutation[:,None])
    assert np.all((76+mapping.ravel())%16 == np.arange(76,1210)%16)
    vectors = reconstruct_u_vectors(p['angle_words']/64, p['tree_edges'])
    vectors /= np.linalg.norm(vectors,axis=1,keepdims=True)
    i,j = np.tril_indices(76)
    scale = np.where(i==j,1.,np.sqrt(2.))
    dictionary = vectors[76:,i]*vectors[76:,j]*scale
    new_w, groups = project(dictionary, p['W'], mapping, permutation)
    offset = p['H2_I']-p['W'].sum(axis=1)
    words = np.concatenate([p['angle_words'][:76],p['angle_words'][76:][mapping].reshape(-1,75)])
    candidate = dict(p)
    candidate.update(W=new_w, H2_I=offset[permutation]+new_w.sum(axis=1),
                     U=vectors[76:][mapping],angle_words=words)
    np.testing.assert_allclose(candidate['H2_I']-candidate['W'].sum(axis=1),offset[permutation],
                               rtol=0,atol=2e-12)
    np.testing.assert_array_equal(candidate['angle_words'][:76],p['angle_words'][:76])
    np.testing.assert_array_equal(candidate['angle_words'][76:],p['angle_words'][76:][mapping].reshape(-1,75))
    candidate_path=root/'warmstart.npz'
    np.savez(candidate_path,**candidate)
    before=time.perf_counter()
    inputs=verify.load_inputs(candidate)
    metrics=verify.evaluate_words(inputs,words,p['tree_edges'],7)
    metrics={k:(bool(v) if isinstance(v,(bool,np.bool_)) else float(v)) for k,v in metrics.items()}
    elapsed=time.perf_counter()-before
    heuristic=verify.heuristic_costs(76,9,126,45,7)
    report=dict(source_npz_sha256=SOURCE_SHA,
                mapping_npz_sha256=hashlib.sha256(mapping_path.read_bytes()).hexdigest(),
                candidate_npz_sha256=hashlib.sha256(candidate_path.read_bytes()).hexdigest(),
                source='tmp/exp258/submission.zip:dfthcsos/submission.npz',mapping=str(mapping_path),
                target_to_source_groups=permutation.tolist(),W_shape=list(new_w.shape),
                source_span_screen_floor_Ha=screen['independently_projected_floor'],
                official_metrics=metrics,official_accuracy_pass=bool(verify.passes_accuracy(metrics)),
                groups=groups,native_offset_max_error=float(np.max(np.abs(
                    candidate['H2_I']-new_w.sum(axis=1)-offset[permutation]))),
                resource_heuristic=heuristic,
                conditional_total_qubits_assuming35_angle_qubits=heuristic['qubits']+35,
                resource_scope='Model only; no loader circuit, measured Toffoli count or score',
                official_metric_seconds=elapsed,elapsed_seconds=time.perf_counter()-started,
                optimizer_run=False,compile_run=False,native_run=False,
                scope='One groupwise least-squares projection of original X factors, rank45 retained; actual official angle-word accuracy only')
    (root/'summary.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps({k:v for k,v in report.items() if k!='groups'},indent=2))


if __name__=='__main__': run()
