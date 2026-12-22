---
id: exp-188
title: Refit complemented rotations on V11
task: invsqrt
status: running
date: 2026-12-23
---

## Hypothesis

The [Kalidenaiarys V9 construction](https://www.kaggle.com/code/kalidenaiarys/vqcc-chemistry-refit-dqi-risk-audit) can improve V11. Complementing each rotation bit and negating its angle shifts phase by minus the sum of angles. Complementing T and appending S adds one eighth turn. The resulting constant may improve the worst absolute margin.

## Prediction

Expect minimum margin 2.42 to 2.44 trillionths of a turn, 33 rotations at Q36, verified cost below 59160 and projected GM above 33.829 with unchanged M15 and chemistry.

## Method

Use exp-187 tagged V11 data. Solve the complemented model with coefficient matrix B minus one, independently of the notebook angle vector. Compile the optimal shifts on the pinned V11 binary. Run the official full default verifier and recheck the 18-member archive before promotion.

## Status

2026-12-23 fitted V11 at 2.430535 trillionths of a turn. Official full verification started at 02:41 local, PID 21080. Inspect out/full.json and require a full PASS before assembly.
