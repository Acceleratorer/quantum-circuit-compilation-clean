"""Compare each contracted window on arbitrary independent input bits."""
import io
import sys
from pathlib import Path
import json
import hashlib
import numpy as np
from contract import km,load,screen,combine

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'exp-230'))
from lifetimes import compact


def check(archive,destination,records=None):
    lines = load(archive)
    if records is None:
        records = screen(lines)
    rng = np.random.default_rng(232)
    checked = []
    for row in records:
        if not isinstance(row['status'],dict) or row['status']['after']>row['status']['before']:
            continue
        t = row['status']['temporary']
        wires = [j for j in range(36) if j!=t]
        header = '\n'.join(f'APPEND_TO_REGISTER q{j} r0' for j in wires)+'\nREGISTER r0 "x"\n'
        data = rng.integers(0,2,(35,256)).astype(bool)
        for zero in row['status'].get('known_zero',[]):
            if zero!=t: data[wires.index(zero)] = False
        outcomes = []
        for part in (lines[row['start']:row['end']+1],row['replacement']):
            c = km.Circuit(header+'\n'.join(part)+'\n')
            sim = km.Simulator(batch_size=256,seed=232,counting_operations=True)
            reg = km.array(list(c.register_data['x']))
            sim.write_across_shots(reg,data)
            sim.do(c)
            if t<c.num_qubits:
                assert not sim.read_across_shots(km.array([km.q(t)])).any()
            outcomes.append((sim.read_across_shots(reg),
                             np.array([float(sim.read_shot_phase(i))%2 for i in range(256)]),
                             int(sim.operation_statistics().num_toffoli_like)))
        np.testing.assert_array_equal(outcomes[0][0],outcomes[1][0])
        np.testing.assert_array_equal(outcomes[0][1],outcomes[1][1])
        assert outcomes[1][2]==256*row['status']['after']
        checked.append(row['start'])
    rewritten,accepted = combine(lines,records)
    assert checked==accepted
    c = km.Circuit('\n'.join(rewritten)+'\n')
    revised,stats = compact(c)
    buf = io.BytesIO()
    revised.to_file(buf,format='kmb')
    Path(destination).write_bytes(buf.getvalue())
    return dict(windows=len(checked),samples_per_window=256,accepted=accepted,
                before_lines=len(lines),after_lines=len(rewritten),
                resource_stats=stats,sha256=hashlib.sha256(buf.getvalue()).hexdigest())


if __name__=='__main__':
    print(json.dumps(check(*sys.argv[1:]),indent=2))
