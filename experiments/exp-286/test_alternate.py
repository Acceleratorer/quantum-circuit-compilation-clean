"""Small independent direct-error checks of alternating phase invariants."""
import contextlib
import io
import sys
import numpy as np
from alternate import weight_phase,grid_phase,direct_body,packed_rows,factors


def main():
    sys.path.insert(0,'tmp/competition_data_refresh/verifiers/dfthcsos')
    from scoreinfra.dfthc_math import reconstruct_u_vectors as decode
    rng=np.random.default_rng(286);edges=np.array([[0,1],[0,2],[1,3],[1,4]])
    words=rng.integers(0,128,size=(6,4));u=decode(words/64,edges).reshape(2,3,5)
    w=rng.normal(size=(2,3,2));target_words=words.copy();target_words[0,0]=(target_words[0,0]+1)%128
    x=factors(packed_rows(decode(target_words/64,edges)),w*.9)
    flat=x.transpose(1,0,2).reshape(15,-1);target=flat@flat.T+.02*np.eye(15)
    body=dict(angle_words=words.copy(),U=u.copy(),W=w.copy(),tree_edges=edges)
    initial=direct_body(body,target,decode);values=[initial]
    def checkpoint(candidate,error,metadata):
        actual=direct_body(candidate,target,decode)
        np.testing.assert_allclose(error,actual,atol=1e-10)
        assert error<values[-1];values.append(error)
        np.testing.assert_array_equal(candidate['angle_words'],words);np.testing.assert_array_equal(candidate['U'],u)
    weighted,wr=weight_phase(body,target,decode,seconds=15,maxiter=30,checkpoint=checkpoint)
    assert wr['final_direct_error2_Ha']<initial
    np.testing.assert_array_equal(weighted['angle_words'],words);np.testing.assert_array_equal(weighted['U'],u)
    with contextlib.redirect_stdout(io.StringIO()):
        gridded,gr=grid_phase(weighted,target,decode,seconds=30,max_moves=2,seed=286)
    np.testing.assert_array_equal(gridded['W'],weighted['W'])
    assert direct_body(gridded,target,decode)<=direct_body(weighted,target,decode)+1e-12
    np.testing.assert_array_equal(body['W'],w);np.testing.assert_array_equal(body['angle_words'],words)
    print('PASS:direct monotonic W checkpoints; frozen U/words; grid freezes W; source remains unchanged')


if __name__=='__main__':main()
