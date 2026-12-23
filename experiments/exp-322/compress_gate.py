"""Continuous C=45 to C=36 Gram-preserving compression preflight."""
import hashlib
import argparse
import json
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, 'tmp/competition_data_refresh/verifiers/dfthcsos')
import verify
from scoreinfra.dfthc_math import reconstruct_u_vectors, reconstruct_x

SOURCE = '06e259ba9cfda30b26905149977e8ab8e0bf294247a00de488081d7c73e69e30'


def unpack_symmetric(vector, n):
    i,j=np.tril_indices(n);out=np.zeros((n,n));out[i,j]=vector/np.where(i==j,1.,np.sqrt(2.));out[j,i]=out[i,j];return out


def pack_symmetric(matrix):
    i,j=np.tril_indices(matrix.shape[0]);return matrix[i,j]*np.where(i==j,1.,np.sqrt(2.))


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--output',type=Path,default=Path('tmp/exp322'));args=parser.parse_args()
    root=args.output;root.mkdir(exist_ok=False)
    source=Path('tmp/exp258/inputs/submission.npz')
    assert hashlib.sha256(source.read_bytes()).hexdigest()==SOURCE
    inputs=verify.load_inputs(source)
    with np.load(source,allow_pickle=False) as z:
        words=z['angle_words'];edges=z['tree_edges'];u=reconstruct_u_vectors(words/64,edges)[76:].reshape(9,127,76)
        w=np.asarray(z['W'],dtype=np.float64)
    x_full=reconstruct_x(u,w)
    i,j=np.tril_indices(76);scale=np.where(i==j,1.,np.sqrt(2.))
    x=np.asarray([x_full[r,c][i,j]*scale for r in range(9) for c in range(45)]).reshape(9,45,-1)
    target=inputs.ref['tei']
    packed_target=target[i[:,None],j[:,None],i,j]*scale[:,None]*scale
    shift=np.outer(inputs.S[i,j]*scale,i==j);packed_target+=(shift+shift.T)/2;packed_target=(packed_target+packed_target.T)/2
    baseline=float(np.linalg.norm(x.reshape(405,-1).T@x.reshape(405,-1)-packed_target))
    rows=[]
    for keep in (44,40,36,32):
        reduced=[];dropped=[]
        for group in range(9):
            block=x[group]
            eigval,eigvec=np.linalg.eigh(block@block.T)
            eigval=np.maximum(eigval,0.);order=np.argsort(eigval)[::-1]
            tail=max(float(np.sum(eigval[order[keep:]])),0.)
            dropped.append(float(np.sqrt(tail)))
            # Rows are sqrt(lambda) times left singular directions in packed space.
            reduced.append((eigvec[:,order[:keep]].T@block))
        candidate=np.asarray(reduced).reshape(9*keep,-1)
        error=float(np.linalg.norm(candidate.T@candidate-packed_target))
        rows.append(dict(C=keep,latent_rank=9*keep,continuous_tensor_error=error,
                         error_ratio_to_20mHa=error/.02,
                         discarded_group_frobenius=dropped,
                         heuristic_toffoli=int(verify.heuristic_costs(76,9,127,keep,7)['toffoli']),
                         no_quantized_vectors=True,no_official_score=True))
    report=dict(status='complete',source_npz_sha256=SOURCE,official_verifier_sha256=hashlib.sha256(Path(verify.__file__).read_bytes()).hexdigest(),baseline_tensor_error=baseline,rows=rows,scope='Continuous Gram spectral compression only. These vectors are not 7-bit angle words and are not a submission.')
    (root/'compress_gate.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))


if __name__=='__main__':main()
