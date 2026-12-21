"""Distinguish binary rank and ensure the trace observer is nonmutating."""
import numpy as np
from rank_witness import pivots
from features import trace


def check():
    assert len(pivots([0,0,0]))==0
    assert len(pivots([1,2,4]))==3
    assert len(pivots([0b110,0b101,0b011]))==2
    text='CCX q0 q1 q2\nCCX q0 q1 q2\n'
    xs=np.arange(4,dtype=np.uint64);seen=[]
    def observer(line,op,q):
        assert isinstance(q,tuple)
        seen.append((line,op,q))
    a=trace(text,xs,width=2,nq=3)
    b=trace(text,xs,width=2,nq=3,observer=observer)
    np.testing.assert_array_equal(a['phase'],b['phase'])
    assert len(seen)==2 and seen[0][2][2]!=0 and seen[1][2][2]==0
    print('PASS: binary-rank fixtures and observer snapshots/default behavior')


if __name__=='__main__':check()
