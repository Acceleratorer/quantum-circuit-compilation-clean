"""Check all six split identities independently of the compiler."""

import unittest
from importlib import import_module
from itertools import product

planner = import_module("experiments.exp-f204.build")


class ProductSplitTests(unittest.TestCase):
    def test_six_ordered_bases(self):
        a, b = 170, 204
        choices = [seq for seq in planner.alternatives(0, a, b) if len(seq) == 2]
        self.assertEqual(len(choices), 6)
        for seq in choices:
            for u, v, i in product(range(2), range(2), range(8)):
                expected = (u ^ ((a >> i) & 1)) & (v ^ ((b >> i) & 1))
                result = 0
                high = [0, u, v, u ^ v]
                for _, left, right, (x, y, overlap, correction) in seq:
                    result ^= (high[x] ^ (left >> i & 1)) & (high[y] ^ (right >> i & 1))
                    result ^= high[overlap] ^ (correction >> i & 1)
                self.assertEqual(result, expected)

    def test_dependent_low_factors_stay_direct(self):
        for a, b in [(170, 170), (0, 170), (170, 0)]:
            self.assertEqual(list(planner.alternatives(0, a, b)), [[(0, a, b, "both")]])
