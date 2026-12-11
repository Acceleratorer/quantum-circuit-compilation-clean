---
id: exp-166
title: Kaliden chemistry refit hybrid
task: portfolio
date: 2026-12-11
status: submitted
---

# exp-166 - Kaliden chemistry refit

This candidate keeps the exp-165 DQI and inverse-square-root members byte for
byte and replaces only `dfthcsos/submission.npz` with the refit from
`kalidenaiarys/vqcc-apex-chemistry-offset-refit`. All 15 ANGLE circuits are
unchanged.

## Verification

The unchanged local chemistry verifier returned `PASS` with score
`244111036.885797`, 12,862 Toffolis, 405 qubits, 78,016 verified shots, and
`angles_within_cap=true`. The archive has 18 members and `testzip()` returned
`PASS`.

The resulting local GM projection is `33.6318018156627`, a tiny improvement
over exp-165's `33.6318005902521`. Kaggle submission `59708689` was accepted;
its public score was pending when this record was created.
