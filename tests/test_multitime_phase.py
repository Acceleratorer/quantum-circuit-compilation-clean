import unittest
from importlib import import_module

phase = import_module("experiments.exp-f203.phase")


class MultiTimePhaseTests(unittest.TestCase):
    def test_absorb_with_pair_before_and_after(self):
        result = phase.screen(["CCX q0 q1 q2", "CCZ q0 q1 q3"], 1)
        self.assertEqual(len(result["matches"]), 1)
        terms = result["matches"][0]
        self.assertEqual({i for i, a, b in terms if a >= 0}, {1, 2})

    def test_independent_product_survives(self):
        result = phase.screen(["CX q1 q0", "CCX q0 q1 q2", "CCZ q0 q3 q4"], 1)
        self.assertFalse(result["matches"])

    def test_polynomial_basis_is_a_snapshot(self):
        basis = {}
        source = {1, 2}
        phase.insert(basis, source, {(1, 0, 0)})
        source.clear()
        self.assertEqual(basis[2][0], {1, 2})
