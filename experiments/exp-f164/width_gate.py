"""DQI width (Q^2) headroom arithmetic for exp-f164.

The competition's DQI cost is R(eps+) * Q^2 * T. This tool answers a single
question from recorded receipts: for a fixed portfolio, what (Q, T) pairs of the
DQI member tie the current rank-1 score, and how much does each lever move?

Input is a JSON file with the component costs and the reference (sample) costs,
all as recorded by the official verifier:

    {
      "reference": {"invsqrt": ..., "dqi": ..., "dfthcsos": ...},
      "current":   {"invsqrt": ..., "dqi": ..., "dfthcsos": ...},
      "leader_score": ...,
      "dqi": {"Q": 900, "R": 1.1912604648},
      "syndrome_floor_Q": 840
    }

Run with the repo venv:
    .venv/Scripts/python.exe -I -B experiments/exp-f164/width_gate.py <cfg.json>

It writes the report to stdout as JSON. Numbers are score-equivalence targets,
not measurements of the leader's circuits.
"""

import json
import math
import sys


def portfolio_score(reference, current):
    """Geometric mean of per-task improvement factors (competition metric)."""
    factors = [reference[k] / current[k] for k in ("invsqrt", "dqi", "dfthcsos")]
    return math.prod(factors) ** (1.0 / 3.0)


def dqi_cost(q, t, r):
    return r * q * q * t


def report(cfg):
    ref = cfg["reference"]
    cur = cfg["current"]
    leader = cfg["leader_score"]
    q0 = cfg["dqi"]["Q"]
    r = cfg["dqi"]["R"]
    floor = cfg["syndrome_floor_Q"]

    score = portfolio_score(ref, cur)
    # score is proportional to cost_product ** (-1/3); to reach `leader` the
    # DQI cost alone must fall by this factor when the other tasks are fixed.
    need = (leader / score) ** 3
    dqi_needed = cur["dqi"] / need
    t_now = cur["dqi"] / (r * q0 * q0)

    # T bound at fixed Q, and Q bound at fixed T.
    t_bound = dqi_needed / (r * q0 * q0)
    q_bound = math.sqrt(dqi_needed / (r * t_now))

    width = []
    for q in range(q0, floor - 1, -5):
        c = dqi_cost(q, t_now, r)
        width.append(
            {
                "Q": q,
                "dqi_cost": c,
                "portfolio_score": score * (cur["dqi"] / c) ** (1.0 / 3.0),
                "meets_leader": c <= dqi_needed,
            }
        )

    # T bound needed at the syndrome floor.
    t_at_floor = dqi_needed / (r * floor * floor)

    # A rough split of the required product reduction back into each task:
    # how much each component would have to shrink if it were the only lever.
    single_lever = {
        k: {"current": cur[k], "needed": cur[k] / need, "reduction_pct": (1 - 1 / need) * 100}
        for k in ("invsqrt", "dqi", "dfthcsos")
    }

    return {
        "portfolio_score_local": score,
        "leader_score": leader,
        "product_improvement_factor_needed": need,
        "product_reduction_pct_needed": (1 - 1 / need) * 100,
        "dqi": {
            "Q": q0,
            "R": r,
            "mean_T_now": t_now,
            "cost_now": cur["dqi"],
            "cost_needed": dqi_needed,
            "T_bound_at_same_Q": t_bound,
            "T_change_pct_at_same_Q": (t_bound / t_now - 1) * 100,
            "Q_bound_at_same_T": q_bound,
            "syndrome_floor_Q": floor,
            "T_bound_at_floor": t_at_floor,
            "T_change_pct_at_floor": (t_at_floor / t_now - 1) * 100,
            "floor_reaches_leader_at_current_T": dqi_cost(floor, t_now, r) <= dqi_needed,
        },
        "width_sweep_at_current_T": width,
        "single_lever": single_lever,
    }


def main(argv):
    if len(argv) != 2:
        print(__doc__, file=sys.stderr)
        return 2
    with open(argv[1], "r", encoding="utf-8") as fh:
        cfg = json.load(fh)
    print(json.dumps(report(cfg), indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
