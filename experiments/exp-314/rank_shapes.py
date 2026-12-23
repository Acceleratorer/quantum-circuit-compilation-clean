"""Numerical PSD-rank gate and hypothetical resource shapes for benign Chemistry.

This is an unrestricted symmetric-matrix relaxation, not a grouped or
quantized DFTHC factorization and not a certified interval bound.
"""
import hashlib
import json
import math
from pathlib import Path
import sys
import time

import numpy as np
from scipy.linalg import eigh


def rank_error(eigenvalues,rank):
    positive=np.maximum(np.asarray(eigenvalues),0)[::-1]
    negative=np.minimum(np.asarray(eigenvalues),0)
    return float(np.sqrt(np.sum(negative*negative)+np.sum(positive[rank:]*positive[rank:])))


def main():
    started=time.monotonic();root=Path('tmp/exp314');root.mkdir(exist_ok=False)
    source=Path('tmp/exp258/inputs/submission.npz')
    assert hashlib.sha256(source.read_bytes()).hexdigest()=='06e259ba9cfda30b26905149977e8ab8e0bf294247a00de488081d7c73e69e30'
    sys.path.insert(0,'tmp/competition_data_refresh/verifiers/dfthcsos')
    import verify
    from scoreinfra.dfthc_math import reconstruct_u_vectors,reconstruct_x
    inputs=verify.load_inputs(source)
    with np.load(source,allow_pickle=False) as z:words=z['angle_words'];edges=z['tree_edges']
    vectors=reconstruct_u_vectors(words/64,edges)[76:].reshape(9,127,76)
    x=reconstruct_x(vectors,inputs.w)
    i,j=np.tril_indices(76);scale=np.where(i==j,1.,np.sqrt(2.))
    packed=(x[...,i,j]*scale).reshape(405,-1)
    target=inputs.ref['tei'][i[:,None],j[:,None],i,j]*scale[:,None]*scale
    shift=np.outer(inputs.S[i,j]*scale,i==j);target+=(shift+shift.T)/2
    native=json.loads(Path('tmp/github_publish/evals/2026-12-21-exp258/chemistry_local_full.json').read_text())
    residual=float(np.linalg.norm(packed.T@packed-target))
    assert math.isclose(residual,native['metrics']['error_2'],abs_tol=1e-9)
    asymmetry=float(np.linalg.norm(target-target.T));assert asymmetry<1e-9
    target=(target+target.T)/2
    print(json.dumps(dict(stage='official_convention_validated',residual=residual,asymmetry=asymmetry)),flush=True)
    spectrum=eigh(target,eigvals_only=True,driver='evr',check_finite=True)
    floors=[rank_error(spectrum,r) for r in range(len(spectrum)+1)]
    assert floors[405]<=residual+1e-8
    threshold=.02;margin=1e-8
    rank_needed=next(r for r,error in enumerate(floors) if error<=threshold)
    report=dict(status='complete',source_npz_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),
                official_verifier_sha256=hashlib.sha256(Path(verify.__file__).read_bytes()).hexdigest(),
                target_shape=list(target.shape),baseline_tensor_error=residual,target_asymmetry=asymmetry,
                minimum_eigenvalue=float(spectrum[0]),maximum_eigenvalue=float(spectrum[-1]),
                negative_spectrum_floor=floors[-1],numerical_minimum_rank_20mHa=rank_needed,
                numerical_comparison_margin=margin,certified_interval_bound=False,
                numerical_rank_floors=[dict(rank=r,error_Ha=floors[r]) for r in (256,288,320,352,384,405,416,448,480,512)],
                assumptions='Arbitrary real symmetric factors; shared rank-one dictionary, grouping, unit-vector geometry and 7-bit quantization relaxed. Passing this gate is not a feasible candidate.',
                historical_reference_portfolio_score=33.81236,shape_proxies=[])
    shapes=[(9,127,45),(9,95,32),(10,94,32),(11,85,32),(12,78,32),(13,72,32),(14,67,32),(15,63,32)]
    for groups,bases,ensembles in shapes:
        rank=groups*ensembles;addresses=76+groups*bases;selection=(addresses-1).bit_length()
        heuristic=verify.heuristic_costs(76,groups,bases,ensembles,7)
        angles_temporary=128-selection-35
        total_q=int(heuristic['persistent_qubits'])+35+max(int(heuristic['temporary_qubits']),angles_temporary)
        total_t=float(heuristic['toffoli'])+6440
        hypothetical=native['lambda_eff']*total_t*total_q
        report['shape_proxies'].append(dict(R=groups,B=bases,C=ensembles,latent_rank=rank,addresses=addresses,
                   selection_qubits=selection,relaxed_psd_rank_floor=floors[rank],
                   numerical_rank_gate='excluded' if floors[rank]>threshold+margin else 'borderline' if floors[rank]>=threshold-margin else 'passes_relaxation_only',
                   hypothetical_total_toffoli=total_t,hypothetical_total_qubits=total_q,
                   hypothetical_component_cost=hypothetical,
                   hypothetical_aggregate_score=33.81236*(native['score']/hypothetical)**(1/3),
                   assumptions='Retained lambda_eff and 3220 loader Toffolis/pass assumed; no new vectors, weights or loaders constructed',candidate=False))
    report['seconds']=time.monotonic()-started
    (root/'summary.json').write_text(json.dumps(report,indent=2)+'\n')
    np.save(root/'eigenvalues.npy',spectrum)
    print(json.dumps({k:v for k,v in report.items() if k!='shape_proxies'}),flush=True)
    for row in report['shape_proxies']:print(json.dumps(row),flush=True)


if __name__=='__main__':main()
