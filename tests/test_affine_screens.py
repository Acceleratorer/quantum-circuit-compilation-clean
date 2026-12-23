from importlib import import_module
import unittest

scan = import_module('experiments.exp-f189.scan')
search = import_module('experiments.exp-f190.search')
chem = import_module('experiments.exp-f191.search')


class AffineTests(unittest.TestCase):
    def test_rank_excludes_constant(self):
        self.assertEqual(scan.rank([3, 12, 5, 6, 15], 15), 2)

    def test_ccx_excludes_target(self):
        q = [3, 5, 1, 14]
        expr = search.reduce_product('CCX', [0, 1, 2], q, 15)
        self.assertEqual(expr, (1 << 3) | (1 << 4))
        self.assertIsNone(search.reduce_product('CCX', [0, 1, 2], q[:3], 15))

    def test_cswap_invariant(self):
        self.assertEqual(search.reduce_product('CSWAP', [0, 1, 2], [3, 5, 4], 15), 6)
        self.assertIsNone(search.reduce_product('CSWAP', [0, 1, 2], [3, 1, 4], 15))

    def test_loader_roundtrip(self):
        state = [3, 5] + [0]*126
        rows = ['CCX q0 q1 q46', 'CX q46 q11', 'HMR q46 b0', 'CZ q0 q1 if b0']
        loaded = chem.apply(rows, state, 15)
        self.assertEqual(loaded[11], 1)
        self.assertEqual(chem.apply(rows, loaded, 15), state)
        with self.assertRaises(ValueError):
            chem.apply(['X q11 if b0'], state, 15)
