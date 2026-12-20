# Exp-214 • First switches in minimum-length InvSqrt routes

Use the [exp-213 input](../exp-213/README.md) with `python first.py notebook.ipynb`.
Run `python test_first.py` for 30 seeded checks against all four-wire transvections.

At the proposed budget, maximize each pair distance in the control-count integer program. For 19 pairs the maximum equals the rank of the difference. Each switch separating such a pair must lower that rank by one. Maximizing each cut count also rules out 13 of 63 cuts at both budgets.

For a forced pair A,B write D = A XOR B. Applying I + u vᵀ on the right of A changes D by (Au)vᵀ. A one-rank drop requires v in the row space of D, Au in the column space of D and wᵀAu = 1 where wᵀD = vᵀ. These conditions also work when B receives the switch since vᵀu = 0. Intersect those spaces, enumerate v, then count solutions for u by elimination.

| Switch budget | Cuts passing | First moves passing |
|---|---:|---:|
| 19 | 50 | 2,965,824 |
| 27 | 50 | 59,946,432 |

These are necessary conditions only. The [counts](../../evals/2026-12-20-exp214/summary.json) omit profile-specific equalities, later switches and phase verification. A search should fix a control profile before enumerating directions. No archive was submitted.

Kaggle snapshot on December 20, 2026 put Accelra at 385/5298 with 33.64876. Rank 300 had 33.65341 and rank 1 had 36.97325.
