"""Compare continuous chemistry error with official metrics and 7-bit angles."""
import io
import json
from pathlib import Path
import sys
import zipfile
import numpy as np


def angles(vectors,edges,reference=None):
    v = np.array(vectors,copy=True)
    out = np.zeros((len(v),len(edges)))
    for k in reversed(range(len(edges))):
        a,b = edges[k]
        theta = np.arctan2(v[:,b],v[:,a])/np.pi
        radius = np.hypot(v[:,a],v[:,b])
        negative = np.zeros(len(v),dtype=bool)
        if reference is not None:
            target = reference[:,k]
            positive_distance = abs((theta-target+1)%2-1)
            negative_distance = abs((theta+1-target+1)%2-1)
            negative = negative_distance<positive_distance
            theta = np.where(negative,theta+1,theta)
            theta = np.where(radius<1e-15,target,theta)
        out[:,k] = theta
        v[:,a] = np.where(negative,-radius,radius)
        v[:,b] = 0
    np.testing.assert_allclose(abs(v[:,0]),1,atol=1e-12)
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
    reference = p['angle_words'][76:]/64 if len(flat)==len(p['angle_words'])-76 else None
    theta = angles(flat,p['tree_edges'],reference)
    reconstructed = reconstruct_u_vectors(theta,p['tree_edges'])
    signs = np.sign((reconstructed*flat).sum(1))
    np.testing.assert_allclose(reconstructed*signs[:,None],flat,atol=1e-12)
    rounded = np.rint(theta*64).astype(np.int64)%128
    quantized = reconstruct_u_vectors(rounded/64,p['tree_edges']).reshape(u.shape)
    report = {}
    if reference is not None:
        source = p['angle_words'][76:]
        live = np.zeros((len(source),76),dtype=bool)
        live[:,0] = True
        care = np.zeros(source.shape,dtype=bool)
        for k,(a,b) in enumerate(p['tree_edges']):
            care[:,k] = live[:,a]
            live[:,b] = live[:,a] & (source[:,k]%64!=0)
            live[:,a] &= source[:,k]%64!=32
        report['quantization'] = dict(reference_chart=True,
            changed_entries=int((rounded!=source).sum()),
            changed_live_entries=int(((rounded!=source)&care).sum()))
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
