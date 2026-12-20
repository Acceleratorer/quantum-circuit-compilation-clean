"""Compare continuous chemistry error with official metrics and 7-bit angles."""
import io
import json
from pathlib import Path
import sys
import zipfile
import numpy as np


def angles(vectors,edges):
    v = np.array(vectors,copy=True)
    out = np.zeros((len(v),len(edges)))
    for k in reversed(range(len(edges))):
        a,b = edges[k]
        out[:,k] = np.arctan2(v[:,b],v[:,a])/np.pi
        v[:,a] = np.hypot(v[:,a],v[:,b])
        v[:,b] = 0
    np.testing.assert_allclose(v[:,0],1,atol=1e-12)
    np.testing.assert_allclose(v[:,1:],0,atol=1e-12)
    return out


def run(archive,verifier_dir,directory):
    sys.path.insert(0,verifier_dir)
    import verify
    from scoreinfra.dfthc_math import evaluate_dfthc_vectors,reconstruct_u_vectors
    with zipfile.ZipFile(archive) as z:
        p = dict(np.load(io.BytesIO(z.read('dfthcsos/submission.npz'))))
    inp = verify.load_inputs(p)
    directory = Path(directory)
    trained = np.load(directory/'best.npz')
    u,w = trained['U'],trained['W']
    flat = u.reshape(-1,76)
    theta = angles(flat,p['tree_edges'])
    np.testing.assert_allclose(reconstruct_u_vectors(theta,p['tree_edges']),flat,atol=1e-12)
    rounded = np.rint(theta*64).astype(np.int64)%128
    quantized = reconstruct_u_vectors(rounded/64,p['tree_edges']).reshape(u.shape)
    report = {}
    for name,vec in [('continuous',u),('quantized',quantized)]:
        metrics = evaluate_dfthc_vectors(np.concatenate([trained['one_body'],vec.reshape(-1,76)]),
                    w,-w.sum(axis=1),inp.S,inp.beta_1,inp.ref,energy_upper=inp.energy_upper)
        report[name] = metrics
        (directory/'audit.json').write_text(json.dumps(report,indent=2))
        print(name,metrics,flush=True)
    summary = json.loads((directory/'summary.json').read_text())
    assert abs(report['continuous']['error_2']-summary['final_error'])<1e-8
    np.savez(directory/'quantized.npz',angle_words=rounded,W=w,U=quantized)
    return report


if __name__=='__main__':
    run(*sys.argv[1:])
