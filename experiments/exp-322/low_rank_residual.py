"""Evaluate spectral C compression via a low-rank residual update."""
import hashlib
import json
import argparse
from pathlib import Path
import sys
import numpy as np

sys.path.insert(0,'tmp/competition_data_refresh/verifiers/dfthcsos')
import verify
from scoreinfra.dfthc_math import reconstruct_u_vectors,reconstruct_x

SOURCE='06e259ba9cfda30b26905149977e8ab8e0bf294247a00de488081d7c73e69e30'

def main():
    parser=argparse.ArgumentParser();parser.add_argument('--C',type=int,default=36);parser.add_argument('--output',type=Path,default=Path('tmp/exp322'));args=parser.parse_args()
    root=args.output;root.mkdir(exist_ok=False);source=Path('tmp/exp258/inputs/submission.npz')
    assert hashlib.sha256(source.read_bytes()).hexdigest()==SOURCE
    inputs=verify.load_inputs(source)
    with np.load(source,allow_pickle=False) as z:
        words=z['angle_words'];edges=z['tree_edges'];u=reconstruct_u_vectors(words/64,edges)[76:].reshape(9,127,76);w=z['W']
    full=reconstruct_x(u,w);i,j=np.tril_indices(76);scale=np.where(i==j,1.,np.sqrt(2.))
    x=np.asarray([full[r,c][i,j]*scale for r in range(9) for c in range(45)]).reshape(9,45,-1)
    target=inputs.ref['tei'][i[:,None],j[:,None],i,j]*scale[:,None]*scale
    shift=np.outer(inputs.S[i,j]*scale,i==j);target+=(shift+shift.T)/2;target=(target+target.T)/2
    current=x.reshape(405,-1);baseline=float(np.linalg.norm(current.T@current-target));removed=[]
    for group in range(9):
        block=x[group];eigval,eigvec=np.linalg.eigh(block@block.T);order=np.argsort(eigval)[::-1]
        removed.append(eigvec[:,order[args.C:]].T@block)
    removed=np.concatenate(removed,axis=0)
    cross=current@removed.T
    d_norm_sq=float(np.sum((removed@removed.T)**2))
    current_d=float(np.sum(cross**2))
    # T quadratic forms, batched to keep memory bounded.
    target_d=0.
    for start in range(0,len(removed),8):
        chunk=removed[start:start+8]
        target_d+=float(np.sum((chunk@target)*chunk))
    trace_error_d=current_d-target_d
    new_sq=baseline**2+d_norm_sq-2*trace_error_d
    assert new_sq>=-1e-6
    report=dict(status='complete',source_npz_sha256=SOURCE,baseline_error=baseline,removed_vectors=len(removed),
                d_norm_squared=d_norm_sq,trace_current_d=current_d,trace_target_d=target_d,
                trace_error_d=trace_error_d,C=args.C,latent_rank=9*args.C,continuous_error=float(np.sqrt(max(new_sq,0))),
                passes_20mHa=float(np.sqrt(max(new_sq,0)))<=.02,
                heuristic_toffoli=int(verify.heuristic_costs(76,9,127,args.C,7)['toffoli']),
                scope='Exact low-rank residual update for continuous spectral compression; no quantized vectors, official score or submission.')
    (root/'low_rank_residual.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))

if __name__=='__main__':main()
