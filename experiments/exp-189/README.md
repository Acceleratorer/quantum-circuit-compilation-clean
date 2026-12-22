---
id: exp-189
title: Affine wire dependencies at V11 workspace peaks
task: invsqrt
status: planned
date: 2026-12-23
---

## Hypothesis

An affine dependency among the 36 wires could let us store a linear combination instead of reserving a separate scratch wire at each carry peak. A full-rank state on even a subset of valid inputs rules out any 35-wire affine encoding of that state at that point on the sampled branch.

## Prediction

Expect at least ten distinct full-rank intervals and over 40 nonlinear gates entering full rank on the zero-measurement branch. A Q35 rewrite can afford fewer than 47 additional mean Toffolis at the exp-188 rotation cost.

## Method

Simulate exact bit slices on a deterministic subset of valid inputs using the exp-188 circuit. Track the affine rank over GF(2) after nonlinear operations and resets. Use fixed HMR outcomes per branch and compare sampled intermediate states with kickmix. Report the pressure intervals, their endpoints and the arithmetic budget for dropping a wire. No candidate may replace exp-188 without full verification.

## Status

2026-12-23 preregistered.
