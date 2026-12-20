"""Check cubic phase cancellation on every basis input."""
import numpy as np
from contract import km
from phases import fold


def check():
    cases = [
        ['CCZ q0 q1 q2','CX q2 q3','CCZ q0 q1 q3','CX q2 q3'],
        ['X q0','CCZ q0 q1 q2','X q0','CCZ q0 q1 q2'],
        ['X q0','X q1','X q2','CCZ q0 q1 q2','X q0','X q1','X q2','CCZ q0 q1 q2']]
    header = '\n'.join(f'APPEND_TO_REGISTER q{i} r0' for i in range(4))+'\nREGISTER r0 "x"\n'
    data = ((np.arange(128)%16>>np.arange(4)[:,None])&1).astype(bool)
    for lines in cases:
        rewritten,records = fold(lines)
        assert len(records)==1 and records[0]['after']<records[0]['before']
        results = []
        for body in (lines,rewritten):
            c = km.Circuit(header+'\n'.join(body)+'\n')
            sim = km.Simulator(batch_size=128,seed=232)
            reg = km.array(list(c.register_data['x']))
            sim.write_across_shots(reg,data)
            sim.do(c)
            results.append((sim.read_across_shots(reg),[float(sim.read_shot_phase(i))%2 for i in range(128)]))
        np.testing.assert_array_equal(results[0][0],results[1][0])
        np.testing.assert_array_equal(results[0][1],results[1][1])


if __name__=='__main__':
    check()
