"""Check chart preservation against known angles, including zero branches."""
from pathlib import Path
import sys
import numpy as np
import io
import zipfile

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'exp-236'))
from audit import angles


def decode(theta,edges):
    v = np.zeros((len(theta),len(edges)+1))
    v[:,0] = 1
    for k,(a,b) in enumerate(edges):
        p,c = v[:,a].copy(),v[:,b].copy()
        x = theta[:,k]*np.pi
        v[:,a] = np.cos(x)*p-np.sin(x)*c
        v[:,b] = np.sin(x)*p+np.cos(x)*c
    return v


def check():
    rng = np.random.default_rng(237)
    edges = [(0,1),(0,2),(1,3),(2,4),(1,5),(5,6),(0,7)]
    words = rng.integers(0,128,(256,7))
    words[:4,:] = 0
    original = words/64
    v = decode(original,edges)
    theta = angles(v,edges,original)
    rebuilt = decode(theta,edges)
    signs = np.sign((rebuilt*v).sum(1))
    np.testing.assert_allclose(rebuilt*signs[:,None],v,atol=1e-12)
    assert np.array_equal(np.rint(theta*64).astype(int)%128,words)


def check_parent(archive,verifier_dir):
    sys.path.insert(0,verifier_dir)
    from scoreinfra.dfthc_math import reconstruct_u_vectors
    with zipfile.ZipFile(archive) as z:
        p = dict(np.load(io.BytesIO(z.read('dfthcsos/submission.npz'))))
    reference = p['angle_words']/64
    vectors = reconstruct_u_vectors(reference,p['tree_edges'])
    result = angles(vectors,p['tree_edges'],reference)
    assert np.array_equal(np.rint(result*64).astype(int)%128,p['angle_words'])
    print('Preserved all',reference.size,'parent angle entries')


if __name__=='__main__':
    check()
    if len(sys.argv)>1:
        check_parent(*sys.argv[1:])
