"""Compare the rewritten full inverse on small and stratified input draws."""
import sys
import json
import numpy as np
from contract import km,load


def compare(archive,replacement):
    original = km.Circuit('\n'.join(load(archive))+'\n')
    with open(replacement,'rb') as f:
        revised = km.Circuit.from_file(f,format='kmb')
    rng = np.random.default_rng(232)
    xs = np.concatenate([np.repeat(np.arange(1,65),64),
                         *[rng.integers(4**j,min(4**(j+1),3133453),1024) for j in range(11)],
                         rng.integers(1,3133453,1024)])
    assert len(xs)%1024==0
    reports = []
    for c in (original,revised):
        sim = km.Simulator(batch_size=1024,seed=232,counting_operations=True)
        reg = km.array(list(c.register_data['x']))
        pinned = set(map(str,c.register_data['x']))
        scratch = km.array([km.q(i) for i in range(c.num_qubits) if str(km.q(i)) not in pinned])
        phases = []
        for start in range(0,len(xs),1024):
            batch = xs[start:start+1024]
            data = ((batch>>np.arange(22)[:,None])&1).astype(bool)
            sim.clear_for_shot()
            sim.write_across_shots(reg,data)
            sim.do(c)
            np.testing.assert_array_equal(sim.read_across_shots(reg),data)
            assert not sim.read_across_shots(scratch).any()
            phases += [float(sim.read_shot_phase(i))%2 for i in range(1024)]
        reports.append((np.array(phases),int(sim.operation_statistics().num_toffoli_like)))
    np.testing.assert_array_equal(reports[0][0],reports[1][0])
    return dict(samples=len(xs),small_inputs=64,repetitions_per_small_input=64,
                phases_match=True,input_restored=True,scratch_zero=True,
                executed_toffoli=[x[1] for x in reports])


if __name__=='__main__':
    print(json.dumps(compare(*sys.argv[1:]),indent=2))
