import unittest
from importlib import import_module

builder = import_module("experiments.exp-f207.build")
stream = import_module("stream_high")


class HighEncodingTests(unittest.TestCase):
    def test_masks_follow_cx_and_reset(self):
        output = ("out", (1 << 3, 1 << 4), 0, (1 << 128, 1 << 129))
        ops = [("cx", [3, 4]), output]
        masks = stream.solve(ops)
        self.assertEqual((masks[3], masks[4]), (1, 3))
        self.assertIsNone(stream.solve([("reset", [3, 0]), *ops]))
        self.assertIsNone(stream.solve([*ops, ("high", [3, 4, 47], 0)]))

    def test_inconsistent_demands_force_a_switch(self):
        ops = [
            ("out", (1 << 3, 1 << 4), 0, (1 << 128, 0)),
            ("out", (1 << 3, 1 << 4), 1, (1 << 129, 0)),
        ]
        self.assertEqual([m[3] for _, m in stream.partition(ops)], [1, 2])

    def test_mixed_measurement_phase(self):
        lines = ["CCX q0 q2 q46", "CX q3 q46", "HMR q46 b0"]
        q = {0: 170, 2: 240, 3: builder.expand(2)}
        target = (q[0] & q[2]) ^ q[3]
        builder.phase_repair(lines, q, target)
        self.assertEqual(builder.c.prior.certify(lines, [0] * 35), 1)
        with self.assertRaises(ValueError):
            builder.phase_repair([], {0: 170}, 240)
