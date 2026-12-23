"""Regression checks for the full-word chemistry portfolio."""
import json
import unittest
from pathlib import Path

from src.tools.portfolio_receipt import project

ROOT = Path(__file__).resolve().parents[1]
HERE = ROOT / "experiments/exp-f226"


def read(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


class TestPrefix(unittest.TestCase):
    def test_savings_and_coverage(self):
        old = read(HERE.parent / "exp-f207/checks.json")
        checks = read(HERE / "checks.json")
        proofs = read(HERE / "proofs.json")
        self.assertEqual(len(checks), 15)
        savings = {}
        for k, (before, after, proof) in enumerate(zip(old, checks, proofs, strict=True)):
            self.assertEqual((before["loader"], after["loader"], proof["loader"]), (k, k, k))
            self.assertEqual((proof["addresses"], proof["symbolic_word_bits"]), (1219, 35))
            self.assertEqual(after["disagreements"], 0)
            self.assertLessEqual(after["width"], 128)
            if before["ccx"] != after["ccx"]:
                savings[k] = before["ccx"] - after["ccx"]
        self.assertEqual(savings, {1: 3, 5: 5, 7: 6, 11: 6})
        total = sum(row["ccx"] for row in checks)
        self.assertEqual(total, 3474)
        self.assertEqual(read(HERE / "verifier.log")["resources"]["angles_toffoli_per_pass"], total)

    def test_receipts(self):
        config = read(HERE / "receipt.json")
        reports = {k: read(ROOT / path) for k, path in config["reports"].items()}
        result = read(HERE / "results.json")
        actual = project(reports, result["hashes"], config["target"])
        self.assertAlmostEqual(actual["projected_gm"], result["projected_gm"], places=10)
        self.assertLess(actual["costs"]["dfthcsos"], read(HERE.parent / "exp-f207/results.json")["costs"]["dfthcsos"])
