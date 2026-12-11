"""Arithmetic checks for exp-165's chemistry lambda_eff screen.

These pin the numbers the README asserts: the inversion of the exp-163 receipt
back to (lambda_eff, Lambda), the saturation of all three constraints, the
V-shape argument's break-even, and the distributed 16.39% path. They do not
re-run the evaluator sweep (that needs the full stack and ~1 min per point);
the sweep is recorded as a measurement in the README.
"""

import math
import unittest

REF = {"invsqrt": 2076774.23, "dqi": 24439000000000.0, "chem": 3355599588.3155365}
CUR = {
    "invsqrt": 60127.786384860774,
    "dqi": 305026837208.251,
    "chem": 244111283.61454204,
}
LEADER = 35.69941

# exp-163 official receipt for the submitted chemistry.
CHEM_T = 12862.0
CHEM_Q = 405
CHEM_SCORE = 244111283.61454204
E_GAP_SUB = 3.914898000017274
ERR1_SUB = 0.01999999996000004
ERR2_SUB = 0.019999999962014122
LAMBDA_FLOOR = 49.0
E_GAP_FLOOR = 3.914898


def gm(current):
    return math.prod(REF[k] / current[k] for k in current) ** (1.0 / 3.0)


def lambda_eff(eg, lam):
    return math.sqrt(eg * (2.0 * lam - eg))


def invert_lambda(lam_eff, eg):
    return (lam_eff * lam_eff / eg + eg) / 2.0


class Exp165Tests(unittest.TestCase):
    def test_portfolio_matches_recorded_draw(self):
        self.assertAlmostEqual(gm(CUR), 33.63158, delta=0.001)

    def test_receipt_inverts_to_lambda(self):
        lam_eff = CHEM_SCORE / (CHEM_T * CHEM_Q)
        self.assertAlmostEqual(lam_eff, 46.862378, places=5)
        lam = invert_lambda(lam_eff, E_GAP_SUB)
        self.assertAlmostEqual(lam, 282.435, delta=0.01)
        # Round-trip: the inverted Lambda must rebuild the same lambda_eff.
        self.assertAlmostEqual(lambda_eff(E_GAP_SUB, lam), lam_eff, places=9)

    def test_three_constraints_saturated(self):
        self.assertAlmostEqual(E_GAP_SUB / E_GAP_FLOOR, 1.0, places=9)
        self.assertAlmostEqual(ERR1_SUB / 0.020, 1.0, places=8)
        self.assertAlmostEqual(ERR2_SUB / 0.020, 1.0, places=8)

    def test_naive_floor_is_far_below_retained(self):
        # The floor value the independent-lever arithmetic used...
        floor_lam_eff = lambda_eff(E_GAP_FLOOR, LAMBDA_FLOOR)
        self.assertAlmostEqual(floor_lam_eff, 19.192, places=2)
        # ...is 2.44x below the retained solution, which the README refutes as
        # unreachable because all three walls already bind.
        retained = CHEM_SCORE / (CHEM_T * CHEM_Q)
        self.assertAlmostEqual(retained / floor_lam_eff, 2.4418, places=3)

    def test_lambda_eff_is_v_shaped_about_the_submitted_point(self):
        # d(lambda_eff)/dLambda > 0, so raising Lambda raises lambda_eff...
        up = lambda_eff(E_GAP_SUB, 300.0)
        at = lambda_eff(E_GAP_SUB, 282.435)
        self.assertGreater(up, at)
        # ...and lowering E_gap (which is what shrinking W does) also raises it
        # only via the 2*Lambda - E_gap > 0 branch: check the measured pair.
        # Shrink W -> Lambda down, E_gap down. Take the README's 0.995 row.
        shrunk = lambda_eff(4.7314, 308.154)
        self.assertGreater(shrunk, at)  # 53.79 > 46.86: shrinking lost.

    def test_gap_needed_is_16_39_percent(self):
        need = (LEADER / gm(CUR)) ** 3
        self.assertAlmostEqual((1 - 1 / need) * 100, 16.390, places=2)
        self.assertAlmostEqual(need ** (1.0 / 3.0), 1.0615, places=4)

    def test_no_single_lever_reaches_it(self):
        need = (LEADER / gm(CUR)) ** 3
        # invsqrt: cost = Q * C, so only Q can move it; Q=34 is the best
        # "small" step and covers under 6% of the required 16.39%.
        self.assertGreater((1 - 34 / 36) * 100, 0)
        self.assertLess((1 - 34 / 36) * 100, (1 - 1 / need) * 100)
        # DQI Q bound at fixed T is well above the syndrome floor of 840.
        r = 1.1912604648
        t_now = CUR["dqi"] / (r * 900 * 900)
        q_bound = math.sqrt((CUR["dqi"] / need) / (r * t_now))
        self.assertAlmostEqual(q_bound, 822.9, delta=0.2)
        # The Q bound sits BELOW the 840 syndrome floor, so "narrow to q_bound
        # at fixed T" is physically unattainable -- width alone cannot deliver
        # the cut. This is exp-164's finding restated as an inequality.
        syndrome_floor = 840
        self.assertLess(q_bound, syndrome_floor)

    def test_distributed_thirds_path(self):
        need = (LEADER / gm(CUR)) ** 3
        per = need ** (1.0 / 3.0)
        self.assertAlmostEqual((1 - 1 / per) * 100, 5.792, places=2)
        tail = math.log(need) - 3 * math.log(per)
        self.assertAlmostEqual(tail, 0.0, places=12)
        # Concrete per-task targets the README lists.
        self.assertAlmostEqual(12862.0 / per, 12117, delta=1)
        self.assertAlmostEqual(405.0 / per, 381.5, delta=0.2)


if __name__ == "__main__":
    unittest.main()
