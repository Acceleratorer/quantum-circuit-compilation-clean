---
id: exp-181
title: Preserve eigenvector assignments during chemistry refit
task: dfthcsos
status: planned
date: 2026-12-22
---

## Hypothesis

The large finite-difference jumps in exp-180 come from changes in the optimal overlap assignment. Restricting the step to preserve close assignment margins may permit a larger reduction.

## Prediction

Expect an assignment change at step 1e-6 but none at 1e-9 in the exp-180 test direction. Predict at least 1e-8 reduction in effective lambda at Q405 and 12,862 Toffolis.

## Method

Use the same inputs as exp-180. Diagnose changes for positive and negative steps. Generate alternative assignments by forbidding each assigned edge in turn. Linearize near ties using eigenvector derivatives, optimize within a bounded step and recheck actual assignments and feasibility. Run the default chemistry verifier for a gain above 1e-10.
 
## Status

2026-12-22 preregistered.
