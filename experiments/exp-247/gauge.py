"""Integer-exact equivalent encodings of real Givens state preparations."""
import numpy as np


def equivalent_words(words,edges,selected,bits=7):
    """Fold selected angles to [0,pi), preserving each prepared row up to sign."""
    words = np.asarray(words,dtype=np.int64)
    edges = np.asarray(edges,dtype=int)
    assert words.ndim==2 and edges.shape==(words.shape[1],2)
    selected = set(selected)
    assert all(0<=k<words.shape[1] for k in selected)
    modulus,half = 1<<bits,1<<(bits-1)
    assert np.all((0<=words)&(words<modulus))
    signs = np.zeros((len(words),int(edges.max())+1),dtype=bool)
    result = words.copy()
    for k in reversed(range(len(edges))):
        a,b = edges[k]
        z = np.where(signs[:,a]^signs[:,b],-words[:,k],words[:,k])%modulus
        flip = z>=half if k in selected else np.zeros(len(words),dtype=bool)
        result[:,k] = z^(flip.astype(np.int64)*half)
        signs[:,a] ^= flip
        signs[:,b] ^= flip
    return result,np.where(signs[:,0],-1.,1.)
