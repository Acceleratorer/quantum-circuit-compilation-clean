"""Arithmetic checks for exp-f165's chemistry lambda_eff screen.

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

    def test_lambda_eff_rises_away_from_retained_point(self):
        at = lambda_eff(E_GAP_SUB, 282.435)
        # Raising Lambda at fixed gap raises lambda_eff (monotone in Lambda).
        self.assertGreater(lambda_eff(E_GAP_SUB, 300.0), at)
        # The two measured neighbours in the README's sweep, both worse than
        # the retained point. Note shrinking W RAISES E_gap and Lambda, so the
        # blocker there is error_1, not the gap floor.
        self.assertGreater(lambda_eff(4.7314, 308.154), at)  # W*0.995 -> 53.79
        self.assertGreater(lambda_eff(4.6751, 310.224), at)  # W*1.005 -> 53.65
        # At the submitted point d(lambda_eff)/d(E_gap) > 0, so LOWERING the
        # gap would help -- which is why the floor at equality is the binding
        # constraint. Pin the derivative's sign and magnitude.
        eg = E_GAP_SUB
        h = 1e-6
        d = (
            lambda_eff(eg + h, 282.435) - lambda_eff(eg - h, 282.435)
        ) / (2 * h)
        self.assertAlmostEqual(d, 5.9434, places=3)
        self.assertLess(lambda_eff(3.9000, 282.435), at)  # would help, if allowed

    def test_gap_needed_is_16_39_percent(self):
        need = (LEADER / gm(CUR)) ** 3
        self.assertAlmostEqual((1 - 1 / need) * 100, 16.390, places=2)
        self.assertAlmostEqual(need ** (1.0 / 3.0), 1.0615, places=4)

    def test_invsqrt_exchange_rate(self):
        # cost = Q * C; break-even for removing one qubit is C/(Q-1).
        q, cost = 36, CUR["invsqrt"]
        c = cost / q
        self.assertAlmostEqual(c, 1670.2163, places=3)
        self.assertAlmostEqual(c / (q - 1), 47.72, places=1)
        # At zero added Toffoli, removing 3 qubits is -8.33%, under half the
        # 16.39% a solo tie needs.
        self.assertAlmostEqual(((q - 3) * c / cost - 1) * 100, -8.333, places=2)
        self.assertGreater((1 - 1 / ((LEADER / gm(CUR)) ** 3)) * 100, 8.33)

    def test_no_single_lever_reaches_it(self):
        need = (LEADER / gm(CUR)) ** 3
        # invsqrt would need Q <= 30.1 at fixed C -- 6 fewer qubits.
        self.assertAlmostEqual(36 / need, 30.10, places=1)
        # DQI Q bound at fixed T is well above the syndrome floor of 840.
        r = 1.1912604648
        t_now = CUR["dqi"] / (r * 900 * 900)
        q_bound = math.sqrt((CUR["dqi"] / need) / (r * t_now))
        self.assertAlmostEqual(q_bound, 822.9, delta=0.2)
        # The Q bound sits BELOW the 840 syndrome floor, so "narrow to q_bound
        # at fixed T" is physically unattainable -- width alone cannot deliver
        # the cut. This is exp-f164's finding restated as an inequality.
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
