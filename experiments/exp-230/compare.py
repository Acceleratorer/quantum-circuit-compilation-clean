"""Compare an original and reallocated circuit on matched Kickmix shots."""
import json
import sys
import numpy as np
from lifetimes import km,read,compact


def compare(path):
    _,circuit = read(path)
    revised,stats = compact(circuit)
    rng = np.random.default_rng(230)
    xs = rng.integers(1,3133453,128)
    edge = sorted({1,2,3,3133452}|{x for j in range(1,11) for x in (4**j-1,4**j)})
    xs[:len(edge)] = edge
    results = []
    for c in (circuit,revised):
        sim = km.Simulator(batch_size=128,seed=230,counting_operations=True)
        reg = km.array(list(c.register_data['x']))
        data = ((xs>>np.arange(22)[:,None])&1).astype(bool)
        sim.write_across_shots(reg,data)
        sim.do(c)
        np.testing.assert_array_equal(sim.read_across_shots(reg),data)
        pinned = set(map(str,c.register_data['x']))
        scratch = km.array([km.q(j) for j in range(c.num_qubits) if str(km.q(j)) not in pinned])
        assert not sim.read_across_shots(scratch).any()
        phases = np.array([float(sim.read_shot_phase(i))%2 for i in range(128)])
        results.append((phases,int(sim.operation_statistics().num_toffoli_like)))
    np.testing.assert_array_equal(results[0][0],results[1][0])
    assert results[0][1]==results[1][1]
    return dict(path=path,**stats,samples=len(xs),phase_matches=True,
                input_restored=True,scratch_zero=True,executed_toffoli=results[0][1])


if __name__=='__main__':
    for path in sys.argv[1:]:
        print(json.dumps(compare(path)),flush=True)
