"""Test an existing finite affine-width witness on the new numerical circuit."""
import io
import json
from pathlib import Path
import sys

import kickmix as km
import numpy as np

from audit_invsqrt import CIRCUIT_SHA, sha

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent/'exp-261'))
from rank_witness import Found, pivots, trace


def main():
    source = Path('tmp/exp315/inputs/invsqrt.kmb')
    assert sha(source) == CIRCUIT_SHA
    output = Path('tmp/exp315/width_gate.json')
    assert not output.exists()
    circuit = km.Circuit.from_file(source, format='kmb')
    stream = io.BytesIO()
    circuit.to_file(stream, format='kmx')
    fixture = HERE.parents[1]/'evals/2026-12-21-exp261/witness.json'
    xs = np.asarray(json.loads(fixture.read_text())['x_values'], dtype=np.uint64)
    assert len(xs) == len(set(xs.tolist())) == 37
    assert np.all((xs >= 1) & (xs <= 3133452))
    full = (1 << len(xs))-1
    proof = {}

    def observe(line, operation, wires):
        if operation not in ('CCX', 'CSWAP'):
            return
        columns = [full] + list(wires)
        if len(pivots(columns)) != 37:
            return
        rows = [sum(((column >> i) & 1) << j for j, column in enumerate(columns))
                for i in range(37)]
        assert len(pivots(rows)) == 37
        proof.update(line_zero_based=line, operation=operation,
                     augmented_rank=37, minor_rows_as37bit_integers=rows)
        raise Found

    try:
        trace(stream.getvalue().decode(), xs, nq=circuit.num_qubits, observer=observe)
    except Found:
        pass
    record = dict(source_sha256=CIRCUIT_SHA, fixture_sha256=sha(fixture),
                  measurement_history='every HMR result0', x_values=xs.tolist(),
                  witness_found=bool(proof), **proof,
                  scope='A rank-37 witness constrains affine encodings of these same intermediate functions to at least 36 wires. No general quantum-width bound; absence is not an upper bound.')
    output.write_text(json.dumps(record, indent=2)+'\n')
    print(json.dumps({k: v for k, v in record.items()
                      if k not in ('x_values', 'minor_rows_as37bit_integers')}))


if __name__ == '__main__':
    main()
