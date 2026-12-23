from pathlib import Path
import hashlib
import json
import kickmix as km

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
path = ROOT / 'tmp/b182/dqi/dqi_m15.kmb'
receipt = json.loads((HERE.parent / 'exp-f182/dqi.json').read_text())
with path.open('rb') as stream:
    assert hashlib.file_digest(stream, 'sha256').hexdigest() == receipt['circuit_sha256']
c = km.Circuit.from_file(path, format='kmb')
assert len(c) == receipt['num_ops'] and c.num_qubits == receipt['num_qubits']
out = HERE / 'out'
out.mkdir(exist_ok=True)
regs = c.register_data
wires = [str(q) for i in range(receipt['n']) for q in regs[f'S{i}']]
assert len(set(wires)) == len(wires) == receipt['n'] * receipt['degree']
(out / 'inputs.txt').write_text(' '.join(wires))
c.to_file(out / 'm15.kmx')
