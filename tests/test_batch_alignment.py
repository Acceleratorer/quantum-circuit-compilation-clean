import unittest
from importlib import import_module

align = import_module("experiments.exp-f206.align")
certify = align.compiler.certify


class BatchAlignmentTests(unittest.TestCase):
    def test_conditional_constant_phase(self):
        rows = ["X q46", "HMR q46 b0", "NEG if b0"]
        self.assertEqual(certify(rows, [0] * 35), 1)
        with self.assertRaises(AssertionError):
            certify(rows[:-1], [0] * 35)
        with self.assertRaises(AssertionError):
            certify(rows + ["NEG if b0"], [0] * 35)

    def test_rejected_second_operand_rolls_back_first(self):
        v = 1 << 47
        w = 1 << 124
        selected, left = align.batch([(1, v, w), (2, v ^ w, v ^ w)], [], 1, 2)
        self.assertEqual([x[0] for x in selected], [2])
        self.assertEqual([x[0] for x in left], [1])

    def test_repair_order_can_change(self):
        state = [0] * 129
        for i in range(3):
            state[i] = sum(1 << j for j in range(8) if j >> i & 1)
        state[123] = state[0] & state[1]
        state[122] = state[123] & state[2]
        repairs = align.repair_order(state, [0] * 5, 122)
        self.assertEqual([i for i, _ in repairs], [122, 123])
        state[123] = 0
        self.assertIsNone(align.repair_order(state, [0] * 5, 122))
