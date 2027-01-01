# 2027-01-01 — Exp-408 and leaderboard refresh

Exp-408 completed the p=4 BM-state-to-pivot-code branch stage. Its rerun checked
768 valid BM states: both p=4 cases matched Exp-406, all other 766 were exact
identity, both borrowed dirty ancillas were restored, scratch was clear, and
there were zero phase flips. The stage uses 78 qubits and 25 static paid
Toffolis. Its selector guarantees hold only on the valid BM-state subspace; it
is not a complete BM decoder or encoder.

The 00:54:20 UTC Kaggle CLI refresh still confirms V43 ref `60788999` at
34.03373. AnhBaChaCu is rank 543 / 6,184; Entangled Team leads at 38.59177,
leaving a 4.55804 gap. No new submission was made.

Evidence: [Exp-408](../experiments/exp-408-p4-bm-state-to-pivot-stage/README.md),
[leaderboard receipt](../evals/2027-01-01-live-leaderboard-005420Z.json), and
[raw CSV](../evals/leaderboard-2027-01-01T005420Z.csv).
