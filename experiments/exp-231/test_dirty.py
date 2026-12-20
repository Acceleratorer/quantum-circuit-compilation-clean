"""Verify a borrowed AND gadget on every input, including nonzero borrowed data."""
import kickmix as km
import numpy as np


def check():
    header = '\n'.join(f'APPEND_TO_REGISTER q{i} r0' for i in range(5))+'\nREGISTER r0 "x"\n'
    clean = km.Circuit(header+'''CCX q0 q1 q5
CX q5 q3
CZ q5 q4
HMR q5 b0
CZ q0 q1 if b0
''')
    dirty = km.Circuit(header+'''CX q2 q3
CZ q2 q4
CCX q0 q1 q2
CX q2 q3
CZ q2 q4
CCX q0 q1 q2
''')
    xs = np.arange(128)%32
    data = ((xs>>np.arange(5)[:,None])&1).astype(bool)
    expected = data.copy()
    product = data[0]&data[1]
    expected[3] ^= product
    phase = (product&data[4]).astype(int)
    for c,gates in ((clean,128),(dirty,256)):
        sim = km.Simulator(batch_size=128,seed=231,counting_operations=True)
        reg = km.array(list(c.register_data['x']))
        sim.write_across_shots(reg,data)
        sim.do(c)
        np.testing.assert_array_equal(sim.read_across_shots(reg),expected)
        np.testing.assert_array_equal([float(sim.read_shot_phase(i))%2 for i in range(128)],phase)
        if c.num_qubits>5:
            assert not sim.read_across_shots(km.array([km.q(5)])).any()
        assert sim.operation_statistics().num_toffoli_like==gates


if __name__=='__main__':
    check()
