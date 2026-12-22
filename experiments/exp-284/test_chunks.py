"""Small chunk restart checks using the unchanged exact-grid helper."""
from pathlib import Path
import contextlib
import io
import sys
import numpy as np
from chunks import optimize,direct_error,packed_rows,factors


def main():
    sys.path.insert(0,'tmp/competition_data_refresh/verifiers/dfthcsos')
    from scoreinfra.dfthc_math import reconstruct_u_vectors
    rng=np.random.default_rng(284)
    words=rng.integers(0,128,size=(6,4));original=words.copy()
    weights=rng.normal(size=(2,3,2));old_weights=weights.copy()
    edges=np.array([[0,1],[0,2],[1,3],[1,4]])
    desired=words.copy();desired[0,0]=(desired[0,0]+1)%128;desired[4,1]=(desired[4,1]-1)%128
    x=factors(packed_rows(reconstruct_u_vectors(desired/64,edges)),weights)
    flat=x.transpose(1,0,2).reshape(15,-1);target=flat@flat.T+.001*np.eye(15)
    initial=direct_error(words,weights,edges,target,reconstruct_u_vectors)
    with contextlib.redirect_stdout(io.StringIO()):
        one,_,first=optimize(words,weights,edges,target,reconstruct_u_vectors,max_steps=1,seconds=30,seed=284)
        two,_,second=optimize(one,weights,edges,target,reconstruct_u_vectors,max_steps=1,seconds=30,seed=285)
    assert first['accepted_steps']==1 and second['accepted_steps']==1
    assert first['final_direct_error2_Ha']<initial
    np.testing.assert_allclose(second['initial_error2_Ha'],first['final_direct_error2_Ha'],atol=1e-12)
    assert second['final_direct_error2_Ha']<first['final_direct_error2_Ha']
    np.testing.assert_array_equal(words,original);np.testing.assert_array_equal(weights,old_weights)
    assert np.count_nonzero(one!=words)==1 and np.count_nonzero(two!=one)==1
    print('PASS:independent seed chunk restart; exact direct norms; single-word moves; immutable input/W')


if __name__=='__main__':main()
