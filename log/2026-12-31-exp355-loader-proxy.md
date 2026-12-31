# Exp-355 compact Chemistry loader proxy

Screened the proposed `(8,64,40)` factorization shape with a 588-address mapped
proxy from W82. The in-house ANF loader planner priced the requested `lb=5,
J=8` geometry at 5,430 Toffolis per pass (10,860 total); the unary proxy is
5,860 per pass (11,720 total). The gate is 5,965 total angle Toffolis, so the
default geometry fails.

A bounded `lb=4..7`, `J=6..10` planner grid found no feasible cell below the
gate. The best proxy cell, `lb=6, J=7`, is 3,377 per pass / 6,754 total at 122
qubits. Other `lb=6, J>=8` and all `lb=7` cells exceed the 128-qubit cap. The
fit was not run because the resource gate failed first. No circuit or official
verification was run, and no Kaggle submission was made.

The mapped W82 table is not the actual compact fit, so this closes the current
proxy screen rather than proving all possible 588-address tables fail. Reopen
only with an actual candidate table whose static planner estimate is at most
2,982 Toffolis per pass (5,964 total).

Evidence: [Exp-355 README](../experiments/exp-355-compact-shape-screen/README.md),
[loader proxy receipt](../evals/2026-12-31-exp355-loader-proxy.json).
