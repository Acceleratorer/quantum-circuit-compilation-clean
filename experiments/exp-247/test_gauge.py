"""Check integer gauge changes against independent forward real rotations."""
import numpy as np
from gauge import equivalent_words


def forward(words,edges,n,bits):
    u = np.zeros((len(words),n))
    u[:,0] = 1
    for k,(a,b) in enumerate(edges):
        theta = words[:,k]*np.pi/(1<<(bits-1))
        c,s = np.cos(theta),np.sin(theta)
        x,y = u[:,a].copy(),u[:,b].copy()
        u[:,a],u[:,b] = c*x-s*y,s*x+c*y
    return u


def check():
    rng = np.random.default_rng(247)
    count = 0
    for bits in (3,5,7):
        for n in (3,5,9,16):
            edges = np.array([(rng.integers(k),k) for k in range(1,n)])
            rng.shuffle(edges)
            words = rng.integers(0,1<<bits,(31,n-1))
            before = forward(words,edges,n,bits)
            for selected in ([],[0],list(range(n-1)),rng.choice(n-1,(n-1)//2,replace=False).tolist()):
                changed,signs = equivalent_words(words,edges,selected,bits)
                np.testing.assert_allclose(forward(changed,edges,n,bits),before*signs[:,None],atol=1e-12)
                assert np.all(changed[:,selected]<(1<<(bits-1)))
                if not selected: np.testing.assert_array_equal(changed,words)
                count += 1
    print('PASS:',count,'encoding cases against independent forward rotations')


if __name__=='__main__': check()
