"""Exact synthesis-map invariance and idempotence on independent small fixtures."""
from types import SimpleNamespace
import numpy as np
from basis import canonicalize

rng=np.random.default_rng(295)
for case in range(30):
    nr,nl,nb=6,5,8
    pivots=sorted(rng.choice(nr*nl,size=nb,replace=False))
    packed=[int(rng.integers(0,1<<p))|(1<<p) for p in pivots]
    x=np.array([[sum(((v>>(t*nr+m))&1)<<t for t in range(nl)) for v in packed] for m in range(nr)],dtype=np.uint32)
    g=[int(rng.integers(0,1<<nb)) for _ in range(12)]
    def direct(matrix,mapping):
        return np.array([[int(np.bitwise_xor.reduce(matrix[m,[i for i in range(nb) if mask>>i&1]],initial=np.uint32(0))) for mask in mapping] for m in range(nr)],dtype=np.uint32)
    expected=direct(x,g)
    an=SimpleNamespace(X0=x.copy(),G=g.copy(),nr=nr,nl=nl,level=[1]*nl)
    report=canonicalize(an)
    assert report['output_map_exact']
    np.testing.assert_array_equal(direct(an.X0,an.G),expected)
    before=an.X0.copy();mapping=list(an.G)
    assert canonicalize(an)['column_xors']==[]
    np.testing.assert_array_equal(an.X0,before);assert an.G==mapping
print('PASS: 30 independent exact maps and canonical-basis idempotence checks')
