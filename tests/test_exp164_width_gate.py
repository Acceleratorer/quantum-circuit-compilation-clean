"""Arithmetic checks for exp-f164's width (Q²) headroom screen."""

import importlib.util
import json
import math
from pathlib import Path
import unittest

HERE = Path(__file__).resolve().parent
REPO = HERE.parent
SPEC = importlib.util.spec_from_file_location(
    "exp164_width_gate", HERE.parent / "experiments" / "exp-f164" / "width_gate.py"
)
width_gate = importlib.util.module_from_spec(SPEC)
assert SPEC.loader is not None
import sys

sys.modules[SPEC.name] = width_gate
SPEC.loader.exec_module(width_gate)


class WidthGateTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with open(HERE.parent / "experiments" / "exp-f164" / "width_gate.json", "r", encoding="utf-8") as fh:
            cls.cfg = json.load(fh)
        cls.report = width_gate.report(cls.cfg)

    def test_portfolio_score_matches_recorded_public_draw(self):
        # Local GM should be within 0.001 of the 33.63197 Kaggle draw.
        self.assertAlmostEqual(self.report["portfolio_score_local"], 33.63197, delta=0.001)

    def test_dqi_cost_is_quadratic_in_q(self):
        r = self.report["dqi"]
        t = r["mean_T_now"]
        cost900 = width_gate.dqi_cost(900, t, self.cfg["dqi"]["R"])
        cost45 = width_gate.dqi_cost(845, t, self.cfg["dqi"]["R"])
        # (845/900)^2 = 0.8814
        self.assertAlmostEqual(cost45 / cost900, (845 / 900) ** 2, places=12)

    def test_t_bound_at_fixed_q_is_16pct(self):
        self.assertAlmostEqual(
            self.report["dqi"]["T_change_pct_at_same_Q"], -16.1358, places=3
        )

    def test_q_bound_at_fixed_t_is_824(self):
        self.assertAlmostEqual(self.report["dqi"]["Q_bound_at_same_T"], 824.2, places=1)

    def test_floor_alone_does_not_reach_leader(self):
        # 840 qubits at today's T still misses the tie; residual T is ~-3.7%.
        self.assertFalse(self.report["dqi"]["floor_reaches_leader_at_current_T"])
        self.assertAlmostEqual(
            self.report["dqi"]["T_change_pct_at_floor"], -3.7273, places=3
        )

    def test_width_sweep_is_monotonic_and_hits_floor(self):
        sweep = self.report["width_sweep_at_current_T"]
        self.assertEqual(sweep[0]["Q"], 900)
        self.assertEqual(sweep[-1]["Q"], self.cfg["syndrome_floor_Q"])
        scores = [row["portfolio_score"] for row in sweep]
        self.assertEqual(scores, sorted(scores))
        # The floor is worth >1.5 portfolio points over the current entry.
        self.assertGreater(scores[-1] - self.report["portfolio_score_local"], 1.5)

    def test_single_lever_requirements_agree(self):
        need = self.report["product_improvement_factor_needed"]
        for key in ("invsqrt", "dqi", "dfthcsos"):
            row = self.report["single_lever"][key]
            self.assertAlmostEqual(row["needed"], row["current"] / need, places=6)


if __name__ == "__main__":
    unittest.main()
