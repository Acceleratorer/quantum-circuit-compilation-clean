import unittest
from importlib import import_module
from itertools import product

compiler = import_module("experiments.exp-f205.build")
encode = import_module("encode")


class EncodedProductTests(unittest.TestCase):
    def test_solve_preserves_controls_and_realizes_demands(self):
        a, b, c = (1 << i for i in (47, 48, 49))
        rows = [a ^ b, b ^ c ^ (3 << 124), a ^ (4 << 124)]
        masks = encode.solve(rows)
        for v in rows:
            self.assertEqual(
                v >> 124,
                sum(((v & x).bit_count() % 2) << i for i, x in enumerate(masks)),
            )
        self.assertIsNone(encode.solve(rows + [a]))

    def test_fanout_preserves_both_overlapping_controls(self):
        lines = []
        compiler.update(
            lines,
            {47: 46, 48: 47, 49: 48},
            (1 << 47) | (1 << 49),
            (1 << 48) | (1 << 49),
            7 << 47,
            3,
        )
        for a, b, c, x, y in product(range(2), repeat=5):
            q = {46: a, 47: b, 48: c, 11: x, 12: y}
            for row in lines:
                op, *args = row.split()
                *controls, t = [int(w[1:]) for w in args]
                self.assertIn(op, ("CX", "CCX"))
                q[t] ^= int(all(q[i] for i in controls))
            flip = (a ^ c) & (b ^ c)
            self.assertEqual(
                q,
                {46: a ^ flip, 47: b ^ flip, 48: c ^ flip, 11: x ^ flip, 12: y ^ flip},
            )

    def test_invalid_control_rejected(self):
        with self.assertRaises(AssertionError):
            compiler.update([], {47: 46, 48: 47}, 1 << 47, 1 << 48, 1 << 47, 0)
