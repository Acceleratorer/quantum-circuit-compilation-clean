"""Check the final encoded block and its full portfolio receipt."""
import json
import unittest
from pathlib import Path

from src.tools.portfolio_receipt import project

ROOT = Path(__file__).resolve().parents[1]
HERE = ROOT / "experiments/exp-f227"


def read(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


class TestEncodedTail(unittest.TestCase):
    def test_xor_coverage_and_savings(self):
        before = read(HERE.parent / "exp-f226/checks.json")
        after = read(HERE / "checks.json")
        proofs = read(HERE / "proofs.json")
        self.assertEqual(len(after), 15)
        savings = {1: 6, 5: 3, 7: 3, 11: 3}
        for k, (old, new, proof) in enumerate(zip(before, after, proofs, strict=True)):
            self.assertEqual((old["loader"], new["loader"], proof["loader"]), (k, k, k))
            self.assertEqual(old["ccx"] - new["ccx"], savings.get(k, 0))
            self.assertEqual((proof["addresses"], proof["symbolic_word_bits"]), (1219, 35))
            self.assertEqual(new["disagreements"], 0)
            self.assertLessEqual(new["width"], 128)
        self.assertEqual(sum(r["ccx"] for r in after), 3459)

    def test_only_chemistry_changes(self):
        cfg = read(HERE / "receipt.json")
        reports = {k: read(ROOT / path) for k, path in cfg["reports"].items()}
        result = read(HERE / "results.json")
        old = read(HERE.parent / "exp-f226/results.json")
        for task in ("invsqrt", "dqi"):
            self.assertEqual(result["hashes"][task], old["hashes"][task])
        actual = project(reports, result["hashes"], cfg["target"])
        self.assertEqual(reports["dfthcsos"]["resources"]["angles_toffoli_per_pass"], 3459)
        self.assertAlmostEqual(actual["projected_gm"], result["projected_gm"], places=10)
        self.assertGreater(actual["projected_gm"], old["projected_gm"])
