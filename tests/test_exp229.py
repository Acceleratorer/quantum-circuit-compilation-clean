"""Exercise phase recovery without downloading competition data."""
from importlib import import_module
from pathlib import Path
import json
import unittest

builder = import_module("experiments.exp-f229.build")
HERE = Path(__file__).resolve().parents[1] / "experiments/exp-f229"


class TestMeasurementBasis(unittest.TestCase):
    def test_combination_unlocks_cubic_phase(self):
        # On three bits neither abc nor abc XOR ab is quadratic.
        # Their sum ab permits the remaining sign to use ab times c.
        state = [0] * 129
        state[:3] = [170, 204, 240]
        state[46] = builder.p.m.MASK
        state[17], state[24] = 128, 128 ^ 136
        steps = builder.schedule(state, [0] * 5)
        self.assertEqual(len(steps), 82)
        self.assertEqual(steps[0][:2], (24, [17]))
        live = set(range(11)) | {46}
        for pivot, controls, terms in steps:
            for control in controls:
                self.assertNotIn(control, live)
                state[pivot] ^= state[control]
            phase = 0
            for i, j in terms:
                self.assertTrue({i, j} <= live)
                phase ^= state[i] & state[j]
            self.assertEqual(phase, state[pivot])
            live.add(pivot)

    def test_rejects_unresolved_phase_or_dirty_address(self):
        state = [0] * 129
        state[:3] = [170, 204, 240]
        state[17] = 128
        self.assertIsNone(builder.schedule(state, [0] * 5))
        self.assertIsNone(builder.schedule(state, [1, 0, 0, 0, 0]))

    def test_all_loaders(self):
        before = json.loads((HERE.parent / "exp-f228/checks.json").read_text())
        after = json.loads((HERE / "checks.json").read_text())
        proofs = json.loads((HERE / "proofs.json").read_text())
        self.assertEqual(len(after), 15)
        self.assertEqual(sum(row["ccx"] for row in after), 3415)
        for k, (old, new, proof) in enumerate(zip(before, after, proofs, strict=True)):
            self.assertEqual((old["loader"], new["loader"], proof["loader"]), (k, k, k))
            self.assertEqual((proof["addresses"], proof["symbolic_word_bits"]), (1219, 35))
            self.assertEqual(new["disagreements"], 0)
            self.assertLessEqual(new["width"], 128)
            self.assertLessEqual(new["ccx"], old["ccx"])

    def test_submission_binding(self):
        result = json.loads((HERE / "results.json").read_text())
        receipt = json.loads((HERE / "submission.json").read_text())
        self.assertTrue(result["submitted"])
        self.assertEqual(result["submission_ref"], receipt["submission_ref"])
        self.assertEqual(result["zip_sha256"], receipt["zip_sha256"])
