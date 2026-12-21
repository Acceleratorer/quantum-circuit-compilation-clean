"""Independent tree-gauge invariance checks, including a non-gauge counterexample."""
from pathlib import Path
import hashlib
import sys
import numpy as np
from gauge import SOURCE_SHA,tree_system,low_codes,make_variant


def main():
    path=Path('tmp/exp258/inputs/submission.npz')
    assert hashlib.sha256(path.read_bytes()).hexdigest()==SOURCE_SHA
    p=dict(np.load(path));words=p['angle_words']
    signs,equations,pivots,free,basis=tree_system(p['tree_edges'])
    assert (len(pivots),len(free))==(43,32)
    for i,vector in enumerate(basis):
        assert sum(((vector>>col)&1)<<j for j,col in enumerate(free))==1<<i
        assert all((row&vector).bit_count()%2==0 for row in equations)
    sys.path.insert(0,'tmp/competition_data_refresh/verifiers/dfthcsos')
    from scoreinfra.dfthc_math import reconstruct_u_vectors
    original=reconstruct_u_vectors(words/64,p['tree_edges'])
    target=np.random.default_rng(278).integers(0,2,size=(16,32))
    changed,global_signs,gauges=make_variant(words,signs,free,basis,target)
    actual=reconstruct_u_vectors(changed/64,p['tree_edges'])
    np.testing.assert_allclose(actual,original*global_signs[:,None],rtol=0,atol=1e-12)
    for low,gauge in enumerate(gauges):
        assert all((s&gauge).bit_count()%2==(signs[0]&gauge).bit_count()%2 for s in signs)
    f=((words>>6)^(words>>5))&1
    wrong=reconstruct_u_vectors((words^(f*64))/64,p['tree_edges'])
    error=np.minimum(np.max(np.abs(wrong-original),axis=1),np.max(np.abs(wrong+original),axis=1))
    bad=int(np.count_nonzero(error>1e-12))
    assert bad==760,bad
    print('PASS:systematic32D kernel; random free codes;1219 signed row invariants; clearing all f fails760 rows')


if __name__=='__main__':main()
