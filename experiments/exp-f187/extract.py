"""Read all rotation activation bits from one tagged kickmix simulation per x."""
from decimal import Decimal, getcontext
from fractions import Fraction
import hashlib
import json
from pathlib import Path
import sys

import kickmix as km
import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = HERE / 'out'
sys.path.insert(0, str(ROOT / 'data/verifiers/invsqrt'))
import verify_submission_invsqrt as v

SPEC = v.ProblemSpecInvSqrt.for_n_p(10)
getcontext().prec = 160


def load():
    source = HERE.parent / 'exp-f183/out/invsqrt.kmb'
    receipt = json.loads((HERE.parent / 'exp-f183/invsqrt.json').read_text())
    assert hashlib.sha256(source.read_bytes()).hexdigest() == receipt['circuit_sha256']
    circuit = km.Circuit.from_file(source, format='kmb')
    rows = str(circuit).splitlines()
    indices = [i for i, row in enumerate(rows) if row.startswith('Z_POW ')]
    assert len(indices) == 36
    angles = [Fraction(rows[i].split()[2]) for i in indices]
    return circuit, rows, indices, angles


def phases(circuit, xs, seed):
    batch = 4096
    sim = km.Simulator(batch_size=batch, debug_print=False, counting_operations=False, seed=seed)
    register, _ = v.validate_registers(circuit, SPEC)
    result = np.empty(len(xs), dtype=np.uint64)
    for start in range(0, len(xs), batch):
        block = xs[start:start+batch]
        sim.clear_for_shot()
        sim.write_across_shots(register, v.to_bits(np.resize(block, batch), SPEC.width))
        sim.do(circuit)
        result[start:start+batch] = [v.half_turns_to_units(sim.read_shot_phase(i))
                                     for i in range(len(block))]
    return result


def reconstruct(tags, angles):
    phase = tags & np.uint64(1 << 63)
    for j, a in enumerate(angles):
        phase += ((tags >> np.uint64(62-j)) & np.uint64(1)) * np.uint64(v.half_turns_to_units(a))
    return phase


def main():
    OUT.mkdir(exist_ok=True)
    original, rows, indices, angles = load()
    for j, i in enumerate(indices):
        rows[i] = rows[i].rsplit(' ', 1)[0] + ' ' + format(Decimal(2)**(-1-j), 'f')
    tagged = km.Circuit('\n'.join(rows))
    xs = np.arange(1, SPEC.max_x+1, dtype=np.uint64)
    sample = np.r_[np.arange(256), np.linspace(256, len(xs)-1, 3840, dtype=int)]
    theta = phases(original, xs[sample], 187)
    tags = phases(tagged, xs[sample], 188)
    diff = np.abs((reconstruct(tags, angles) - theta).view(np.int64))
    print('max reconstruction error, units of 2^-64', diff.max(), flush=True)
    assert diff.max() <= len(indices)
    all_tags = phases(tagged, xs, 189)
    assert np.array_equal(tags, all_tags[sample])
    assert not np.any(all_tags & np.uint64((1 << 27)-1))
    np.save(OUT / 'tags.npy', all_tags)
    (OUT / 'check.json').write_text(json.dumps(dict(sample=len(sample), max_units=int(diff.max()))))


if __name__ == '__main__':
    main()
