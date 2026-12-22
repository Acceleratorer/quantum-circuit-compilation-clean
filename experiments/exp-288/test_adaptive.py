"""Oracle tests of adaptive bound stopping, including forced full coverage."""
import numpy as np
from adaptive import select_bounds


def check(exact,lower):
    calls=[]
    def evaluate(ids):
        assert not set(map(int,ids)).intersection(calls)
        calls.extend(map(int,ids));return exact[ids]
    ids,values,record=select_bounds(lower,evaluate)
    np.testing.assert_array_equal(ids,np.array(calls))
    assert len(ids)==len(np.unique(ids))
    assert min(values)==min(exact)
    assert record['certified_sampled_best']
    return ids,record


def main():
    rng=np.random.default_rng(288)
    for _ in range(100):
        exact=rng.normal(size=int(rng.integers(1,1200)))
        lower=exact-rng.exponential(size=len(exact))
        check(exact,lower)
    ids,record=check(np.linspace(0.,1.,97),np.full(97,-100.))
    assert len(ids)==97 and record['all_proposals_queried'] and record['batches']==4
    ids,record=check(np.arange(1024,dtype=float),np.arange(1024,dtype=float))
    assert len(ids)==32 and not record['all_proposals_queried']
    import contextlib,io,sys
    from pathlib import Path
    sys.path.insert(0,str(Path(__file__).parents[1]/'exp-282'))
    from grid import optimize,packed_rows,factors
    from adaptive import adaptive_selector
    sys.path.insert(0,'tmp/competition_data_refresh/verifiers/dfthcsos')
    from scoreinfra.dfthc_math import reconstruct_u_vectors as decode
    words=rng.integers(0,128,size=(6,4));weights=rng.normal(size=(2,3,2))
    edges=np.array([[0,1],[0,2],[1,3],[1,4]])
    desired=words.copy();desired[0,0]=(desired[0,0]+1)%128
    x=factors(packed_rows(decode(desired/64,edges)),weights)
    flat=x.transpose(1,0,2).reshape(15,-1);target=flat@flat.T+.01*np.eye(15)
    with contextlib.redirect_stdout(io.StringIO()):
        baseline,_,_=optimize(words,weights,edges,target,decode,max_steps=1,seconds=30,seed=288)
        adaptive,_,record=optimize(words,weights,edges,target,decode,max_steps=1,seconds=30,seed=288,selection_callback=adaptive_selector)
    np.testing.assert_array_equal(baseline,adaptive)
    assert record['rounds'][0]['selection']['certified_sampled_best']
    print('PASS:100 valid-bound sampled minima; unique on-demand queries; forced full coverage; early certificate')


if __name__=='__main__':main()
