"""Check exact residual updates and the fixed-code-bit restriction."""
import numpy as np
from discrete import greedy


def decode(words):
    t = words[:,0]*np.pi/64
    u = np.column_stack([np.cos(t),np.sin(t),np.zeros((len(t),2))])
    i,j = np.tril_indices(4)
    return u[:,i]*u[:,j]*np.where(i==j,1.,np.sqrt(2.))


def check():
    weights = np.zeros((1,127,2))
    weights[0,0] = [0.5,-0.3]
    for start,goal,accepted in [(16,20,1),(28,32,0)]:
        words = np.full((127,1),start,dtype=int)
        before = words.copy()
        leaves = decode(words)
        x = weights.transpose(0,2,1)@leaves.reshape(1,127,-1)
        desired = words.copy()
        desired[0,0] = goal
        target_x = weights.transpose(0,2,1)@decode(desired).reshape(1,127,-1)
        target = target_x[0].T@target_x[0]
        residual = target-x[0].T@x[0]
        count = greedy(words,leaves,x,residual,weights,decode,[(0.,0,0,1)])
        assert count==accepted
        np.testing.assert_allclose(residual,target-x[0].T@x[0],atol=1e-12)
        assert not ((words^before)&0x63).any()
        if accepted:
            np.testing.assert_allclose(residual,0,atol=1e-12)
        else:
            np.testing.assert_array_equal(words,before)


if __name__=='__main__':
    check()
