---
id: exp-f189
title: Affine wire dependencies at V11 workspace peaks
task: invsqrt
status: done
result: 289 full-rank intervals on the zero branch. Q35 allows 46.947 additional mean Toffolis.
date: 2026-12-23
---

## Hypothesis

An affine dependency among the 36 wires could let us store a linear combination instead of reserving a separate scratch wire at each carry peak. A full-rank state on even a subset of valid inputs rules out any 35-wire affine encoding of that state at that point on the sampled branch.

## Prediction

Expect at least ten distinct full-rank intervals and over 40 nonlinear gates entering full rank on the zero-measurement branch. A Q35 rewrite can afford fewer than 47 additional mean Toffolis at the exp-f188 rotation cost.

## Method

Simulate exact bit slices on a deterministic subset of valid inputs using the exp-f188 circuit. Track the affine rank over GF(2) after nonlinear operations and resets. Use fixed HMR outcomes per branch and compare sampled intermediate states with kickmix. Report the pressure intervals, their endpoints and the arithmetic budget for dropping a wire. No candidate may replace exp-f188 without full verification.

## Results and conclusion

The [screen](results.json) found 289, 295 and 298 full-rank intervals on the zero, one and seeded branches, respectively. Every interval begins at CCX and ends at HMR. Six intermediate or final states per branch matched kickmix on the selected value-gate trace. This comparison checks value propagation, not phase or the branch selector itself. The witnesses establish full affine rank on the sampled branches only. They do not preclude a changed carry schedule.

At Q35 the added mean Toffoli budget is 46.9471 with fixed synthesis costs. Both predictions held. A rewrite paying one extra Toffoli per peak on the sampled traces exceeds that budget. Look for nonlinear gates that already have affine outputs on the valid input domain.

## Reproduction

Restore [exp-f188](../exp-f188/README.md), then run `.venv/Scripts/python.exe -I experiments/exp-f189/scan.py`. The ignored out directory stores all one-based intervals in canonical KMX, with the end line excluded.

## Status

2026-12-23 complete. No candidate generated.
