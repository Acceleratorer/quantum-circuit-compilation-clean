from importlib import import_module
import unittest

proof = import_module('experiments.exp-f198.certify')


class SymbolicLoaderTests(unittest.TestCase):
    def test_corrected_product(self):
        delta = sum(1 << x for x in range(proof.m.N) if x & 3 == 3)
        gates = ['CCX q0 q1 q46', 'CX q46 q11', 'HMR q46 b0', 'CZ q0 q1 if b0']
        self.assertEqual(proof.certify(gates, [delta] + [0]*34), 1)
        for bad in [gates[:-1], gates[:-1]+['HMR q47 b0'], gates + ['CX q11 q12'],
                    gates + ['X q46'], gates + ['X q0']]:
            with self.assertRaises(AssertionError):
                proof.certify(bad, [delta] + [0]*34)

    def test_forbid_target_dependent_controls(self):
        for gate in ['CCX q11 q0 q46', 'HMR q11 b0']:
            with self.assertRaises(AssertionError):
                proof.certify([gate], [0]*35)
