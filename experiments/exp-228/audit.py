"""Recover weights and compare regrouping error with the official word evaluator."""
import io
import json
import sys
import zipfile
from pathlib import Path
import numpy as np


def audit(archive,verifier_dir,path):
    sys.path.insert(0,verifier_dir)
    import verify
    from scoreinfra.dfthc_math import reconstruct_u_vectors
    with zipfile.ZipFile(archive) as z:
        p = dict(np.load(io.BytesIO(z.read('dfthcsos/submission.npz'))))
    data = np.load(path)
    groups = data['groups']
    words = p['angle_words']
    vec = reconstruct_u_vectors(words/64,p['tree_edges'])[76:]
    i,j = np.tril_indices(76)
    scale = np.where(i==j,1.,np.sqrt(2.))
    leaves = vec[:,i]*vec[:,j]*scale
    root = np.linalg.qr(leaves.T,mode='reduced')[0]
    transform = data['blocks']@(root.T@leaves.T)[:,groups].transpose(1,0,2)
    eigenvalues,vectors = np.linalg.eigh(data['covariances'])
    columns = int(data['columns']) if 'columns' in data.files else 19
    w = np.linalg.solve(transform,vectors[:,:,-columns:]*np.sqrt(np.maximum(eigenvalues[:,None,-columns:],0)))
    updated = dict(p,W=w,U=vec[groups],H2_I=np.zeros((len(groups),columns)))
    newwords = np.concatenate([words[:76],words[76:][groups].reshape(-1,75)])
    inputs = verify.load_inputs(updated)
    metrics = verify.evaluate_words(inputs,newwords,p['tree_edges'],7)
    assert abs(metrics['error_2']-data['error_2'])<1e-9
    target = inputs.ref['tei'][i[:,None],j[:,None],i,j]*scale[:,None]*scale
    shift = np.outer(inputs.S[i,j]*scale,i==j)
    target += (shift+shift.T)/2
    span = np.linalg.qr(leaves[np.unique(groups)].T,mode='reduced')[0]
    floor = float(np.linalg.norm(target-span@(span.T@target@span)@span.T))
    result = dict(metrics=metrics,span_floor=floor,error_2_matches=True,
                  new_words=list(newwords.shape),distinct_leaves=len(np.unique(groups)))
    Path(str(path)+'.audit.json').write_text(json.dumps(result,indent=2))
    print(json.dumps(result,indent=2))


if __name__=='__main__':
    audit(*sys.argv[1:])
