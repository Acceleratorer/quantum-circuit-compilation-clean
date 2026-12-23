"""Check scratch reuse and phase preservation across measurements."""
import kickmix as km
import numpy as np
from lifetimes import compact


def check():
    circuit = km.Circuit('''APPEND_TO_REGISTER q0 r0
APPEND_TO_REGISTER q1 r0
APPEND_TO_REGISTER q2 r0
REGISTER r0 "x"
CCX q0 q1 q3
Z_POW q3 0.125
HMR q3 b0
CZ q0 q1 if b0
CCX q1 q2 q4
Z_POW q4 0.0625
HMR q4 b1
CZ q1 q2 if b1
''')
    revised,stats = compact(circuit)
    assert (stats['before'],stats['after'])==(5,4)
    results = []
    for c in (circuit,revised):
        sim = km.Simulator(batch_size=1024,seed=230,counting_operations=True)
        xs = np.arange(1024)%8
        sim.write_across_shots(km.array(list(c.register_data['x'])),
                              ((xs>>np.arange(3)[:,None])&1).astype(bool))
        sim.do(c)
        np.testing.assert_array_equal(sim.read_across_shots(km.array(list(c.register_data['x']))),
                                      ((xs>>np.arange(3)[:,None])&1).astype(bool))
        scratch = km.array([km.q(i) for i in range(3,c.num_qubits)])
        assert not sim.read_across_shots(scratch).any()
        phases = [float(sim.read_shot_phase(i))%2 for i in range(1024)]
        results.append(phases)
        assert sim.operation_statistics().num_toffoli_like==2048
    np.testing.assert_allclose(results[0],results[1],atol=0,rtol=0)
    nested = km.Circuit('''APPEND_TO_REGISTER q0 r0
REGISTER r0 "x"
CX q0 q1
PUSH_CONDITION if b0
HMR q1 b1
POP_CONDITION
CX q0 q2
CX q0 q2
CX q0 q1
''')
    _,stats = compact(nested)
    assert stats['after']==3


if __name__=='__main__':
    check()
