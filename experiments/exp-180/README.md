---
id: exp-180
title: Constrained H2_I refit at fixed angle words
task: dfthcsos
date: 2026-12-22
status: planned
---

## Hypothesis

Changing only H2_I leaves all two-body factors and loader costs unchanged. A constrained step may reduce lambda_eff while keeping the one-body reconstruction within tolerance.

## Prediction

At Q405 and 12862 Toffolis, expect at least 0.000001 lower lambda_eff and positive projected GM change. Reject if no feasible improvement survives the default verifier.

## Method

Use exp-175 arrays and official fixed shifts. Recompute the 76-dimensional one-body eigensystem and assignment at each step, differentiate through the eigenvalues, and minimize the squared effective lambda with an inequality on the squared one-body error. Check gradients by finite differences. Keep the original loader bytes and validate the best feasible improvement with the default verifier.
 
## Status

2026-12-22 preregistered.
