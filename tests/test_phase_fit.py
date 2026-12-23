"""Check the complemented phase identity and the cutting-plane solver."""
from fractions import Fraction
from importlib import import_module
from pathlib import Path
import unittest

import numpy as np

ROOT = Path(__file__).resolve().parents[1]


@unittest.skipUnless((ROOT / 'data/verifiers/invsqrt/verify_submission_invsqrt.py').exists(),
                     'requires competition verifier')
class PhaseFitTests(unittest.TestCase):
    def test_active_set_adds_omitted_input(self):
        fit = import_module('experiments.exp-f187.fit').fit
        matrix = np.ones((3, 1))
        r, delta, _ = fit(matrix, np.array([-1., -1., 3.]), np.ones(3)*5,
                          np.array([0, 1]), [(-10, 10)])
        self.assertEqual(r['rounds'], 2)
        self.assertAlmostEqual(delta[0], -1)
        self.assertAlmostEqual(r['lower'], 3)

    def test_compiled_phase(self):
        build = import_module('experiments.exp-f188.build')
        rows = ['Z_POW q0 0.25', 'Z_POW q1 0.0625']
        circuit = build.compile_rows(rows, [0, 1], [Fraction(1, 4), Fraction(1, 16)], {1: 2.5})
        km = build.km
        sim = km.Simulator(batch_size=64, debug_print=False, counting_operations=False, seed=10)
        sim.clear_for_shot()
        bits = np.array([[bool(i & mask) for i in range(64)] for mask in (1, 2)])
        wires = km.array([km.q(0), km.q(1)])
        sim.write_across_shots(wires, bits)
        sim.do(circuit)
        np.testing.assert_array_equal(bits, sim.read_across_shots(wires))
        for i in range(4):
            expected = 0.125 + (i & 1)*0.125 + ((i >> 1)-1)*(0.03125+2.5e-12)
            self.assertAlmostEqual(float(sim.read_shot_phase(i))/2, expected, places=14)
