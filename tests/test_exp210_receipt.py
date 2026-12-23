"""Receipt checks for the rejected exp-f210 DQI audit."""
import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]


class Exp210ReceiptTests(unittest.TestCase):
    def test_official_receipt_is_bound_to_candidate(self):
        r = json.loads((ROOT / "experiments/exp-f210/results.json").read_text())
        self.assertEqual(r["exp"], "exp-f210")
        self.assertEqual(r["status"], "PASS")
        self.assertEqual(r["verified_shots"], 102400)
        self.assertEqual(r["value_errors"], 2)
        self.assertGreater(r["score"], 304626614249.2581)
        self.assertGreater(r["relative_cost_vs_baseline"], 1.5)
        self.assertEqual(len(r["circuit_sha256"]), 64)


if __name__ == "__main__":
    unittest.main()
