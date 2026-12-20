"""Check rebatched families with official word recovery and resource accounting."""
import io
import json
from pathlib import Path
import sys
import zipfile
import numpy as np
import kickmix as km


def audit(archive,verifier_dir,directory):
    sys.path.insert(0,verifier_dir)
    import verify
    from scoreinfra.circuits import recover_words_from_circuits
    with zipfile.ZipFile(archive) as z:
        p = dict(np.load(io.BytesIO(z.read('dfthcsos/submission.npz'))))
    inputs = verify.load_inputs(p)
    root = Path(directory)
    records = []
    for item in json.loads((root/'summary.json').read_text()):
        if item['status']!='complete':
            continue
        batch = item['batch']
        circuits = []
        for k in range(len(item['slots'])):
            with (root/f'J{batch}'/f'angle_k_{k}.kmb').open('rb') as source:
                circuits.append(km.Circuit.from_file(source,format='kmb'))
        words,layout,toffoli = recover_words_from_circuits(circuits,num_vectors=1219,num_angles=75,seed=234)
        np.testing.assert_array_equal(words,p['angle_words'])
        assert layout.batch_size==batch and layout.brot==7
        assert toffoli==2*item['loader_per_pass']
        resources = verify.resource_costs(inputs,circuits,7,toffoli)
        assert resources['qubits']==item['qubits']
        cost = 46.86214172781673*resources['toffoli']*resources['qubits']
        assert abs(cost/244110051.09578738-item['cost_ratio'])<1e-9
        row = dict(batch=batch,words_match=True,official_recovery=True,
                   resources=resources,cost_at_parent_lambda=cost)
        records.append(row)
        (root/'audit.json').write_text(json.dumps(records,indent=2))
        print(json.dumps(dict(batch=batch,toffoli=resources['toffoli'],qubits=resources['qubits'],
                              cost=cost)),flush=True)


if __name__=='__main__':
    audit(*sys.argv[1:])
