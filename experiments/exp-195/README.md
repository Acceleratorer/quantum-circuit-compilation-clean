---
id: exp-195
title: Recover a separable product basis for full XOR chemistry
task: dfthcsos
status: planned
date: 2026-12-23
---

## Hypothesis

The old loaders may contain a useful product decomposition even though their output depends on the initial target. Evaluate controls on the required forward state and test whether the observed functions can be regenerated using only address-derived monomials.

## Prediction

Expect at least 10 of 15 loaders to admit the split low/high address representation with under 250 CCX each. Target fewer than 4000 CCX per pass.

## Method

Track controls and outputs on all addresses. For each output-directed CCX, check if its controls admit sums of high-only and low-only functions in the 4/7 split. Recover the linear fan-out of each nonlinear product. Synthesize the delta as an independent XOR using address-based cached monomials and direct Clifford corrections. Fall back to exp-194 if necessary. Test alternate inputs and require the official full chemistry verifier.

## Status

2026-12-23 preregistered.
