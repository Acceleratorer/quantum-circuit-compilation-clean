"""Pair-parity phases preserve inputs and require no Toffoli or scratch."""
import sys
from pathlib import Path

import kickmix as km
import numpy as np

from parity_fit import parity_phase
sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'exp-257'))
from features import trace

xs = np.arange(4, dtype=np.uint64)
for sign in (-1, 1):
    text = parity_phase('', 0, 1, sign/16)
    result = trace(text, xs, width=2, nq=2)
    expected = np.array([0, (sign*(1 << 60)) % (1 << 64),
                         (sign*(1 << 60)) % (1 << 64), 0], dtype=np.uint64)
    np.testing.assert_array_equal(result['phase'], expected)
    circuit = km.Circuit(text)
    assert circuit.num_qubits == 2
    assert int(circuit.operation_statistics().num_toffoli_like) == 0
assert parity_phase('X q0\n', 0, 1, 0.) == 'X q0\n'
assert int(km.Circuit(parity_phase('', 0, 1, 1/8)).operation_statistics().num_t_like) == 1
assert int(km.Circuit(parity_phase('', 0, 1, 1/16)).operation_statistics().num_z_pow(min_clifford_hierarchy_level=4)) == 1
print('PASS: complete two-bit parity phases, both signs, input restoration, zero, no scratch/Toffoli, T/rotation classification')
