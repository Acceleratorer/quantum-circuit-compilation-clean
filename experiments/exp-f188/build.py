"""Fit a V11-specific vector using the complemented-bit idea credited in README."""
from decimal import Decimal
from fractions import Fraction
import hashlib
import json
from pathlib import Path
import sys

import kickmix as km
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'exp-f187'))
from extract import OUT, SPEC, load, reconstruct, v
from fit import fit, SCALE


def compile_rows(rows, indices, angles, shifts):
    edits = {}
    for line, angle in zip(indices, angles, strict=True):
        _, wire, value = rows[line].split()
        if angle == Fraction(1, 4):
            edits[line] = [f'X {wire}', rows[line], f'X {wire}', f'Z_POW {wire} 0.5']
        elif line in shifts:
            new = -Decimal(value) - Decimal(str(shifts[line])) * Decimal('2e-12')
            edits[line] = [f'X {wire}', f'Z_POW {wire} {new:f}', f'X {wire}']
    return km.Circuit('\n'.join(op for i, row in enumerate(rows) for op in edits.get(i, [row])))


def main():
    _, rows, indices, angles = load()
    rot = [i for i, a in enumerate(angles) if v.z_pow_class(a) == 'rotation']
    out = HERE / 'out'
    out.mkdir(exist_ok=True)
    path = out / 'invsqrt.kmb'
    if sys.argv[1:] == ['--replay']:
        pinned = json.loads((HERE / 'fit.json').read_text())
        shifts = {int(i): d for i, d in pinned['shifts'].items()}
        assert set(shifts) == {indices[i] for i in rot}
        candidate = compile_rows(rows, indices, angles, shifts)
        staged = out / 'replay.kmb'
        candidate.to_file(staged, format='kmb')
        if hashlib.sha256(staged.read_bytes()).hexdigest() != pinned['sha256']:
            raise ValueError('Replayed candidate hash mismatch')
        staged.replace(path)
        print(pinned['sha256'])
        return
    tags = np.load(OUT / 'tags.npy')
    xs = np.arange(1, SPEC.max_x+1, dtype=np.uint64)
    target, tolerance = v.reference_values(SPEC, xs)
    tol = tolerance * (SCALE / 2**64)
    offset = float(Fraction(1, 8) - sum(angles[i] for i in rot)/2) * SCALE
    error = (reconstruct(tags, angles) - target).view(np.int64) * (SCALE / 2**64)
    slack = tol - np.abs(error)
    active = np.union1d(np.argpartition(slack, 1023)[:1024], np.arange(0, len(xs), 4096))
    matrix = np.empty((len(xs), len(rot)), dtype=np.float32, order='F')
    for j, i in enumerate(rot):
        matrix[:, j] = (tags >> np.uint64(62-i)) & np.uint64(1)
    matrix -= 1
    result, delta, _ = fit(matrix, error + offset, tol, active, [(-10000, 10000)]*len(rot))
    print(offset, result, flush=True)
    assert result['lower'] > 2.16
    shifts = {indices[i]: float(d) for i, d in zip(rot, delta, strict=True)}
    circuit = compile_rows(rows, indices, angles, shifts)
    circuit.to_file(path, format='kmb')
    result.update(offset=offset, shifts=shifts, sha256=hashlib.sha256(path.read_bytes()).hexdigest())
    (HERE / 'fit.json').write_text(json.dumps(result, indent=2) + '\n')


if __name__ == '__main__':
    main()
