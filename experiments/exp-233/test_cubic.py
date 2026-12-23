"""Check cubic feedback contraction and zero-context matrix completions."""
import sys
from pathlib import Path
import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'exp-232'))
from contract import rewrite,complete,km


def check():
    lines = ['CCX q0 q1 q5','HMR q5 b0','CZ q0 q1 if b0',
             'CCZ q2 q3 q4 if b0','CCZ q2 q3 q4 if b0']
    result,status = rewrite(lines,0,4,{5})
    assert status['before']==2 and status['after']==0 and not result
    header = '\n'.join(f'APPEND_TO_REGISTER q{i} r0' for i in range(5))+'\nREGISTER r0 "x"\n'
    c = km.Circuit(header+'\n'.join(lines)+'\n')
    sim = km.Simulator(batch_size=128,seed=233,counting_operations=True)
    data = ((np.arange(128)%32>>np.arange(5)[:,None])&1).astype(bool)
    reg = km.array(list(c.register_data['x']))
    sim.write_across_shots(reg,data)
    sim.do(c)
    np.testing.assert_array_equal(sim.read_across_shots(reg),data)
    np.testing.assert_array_equal([float(sim.read_shot_phase(i))%2 for i in range(128)],np.zeros(128))
    active = int(sim.read_across_shots(km.array([km.b(0)]))[0].sum())
    assert sim.operation_statistics().num_toffoli_like==128+2*active
    rng = np.random.default_rng(233)
    for _ in range(100):
        rows = [1<<i for i in range(4)]
        for _ in range(20):
            a,b = rng.choice(4,2,replace=False)
            rows[a] ^= rows[b]
        free = set(rng.choice(4,2,replace=False).tolist())
        partial = [row & ~sum(1<<i for i in free) for row in rows]
        direction = int(rng.integers(1,16))
        filled = complete(partial,free,direction)
        assert filled is not None
        def apply(matrix,x):
            return sum(((row&x).bit_count()%2)<<i for i,row in enumerate(matrix))
        assert len({apply(filled,x) for x in range(16)})==16
        for x in range(16):
            if all(not x>>i&1 for i in free):
                assert apply(filled,x)==apply(rows,x)


if __name__=='__main__':
    check()
