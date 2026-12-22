---
id: exp-179
title: Simultaneous chemistry column rotations
task: dfthcsos
date: 2026-12-22
status: planned
---

## Hypothesis

Although exp-178 found no improving pair rotation, a joint rotation may descend by cancelling changes on zero weights. The one-sided derivative is piecewise linear in a skew-symmetric generator.

## Prediction

At Q405 and 12,862 Toffolis, predict a negative directional derivative below -0.00001 in at least one rank and positive measured GM gain. Reject if all ranks are stationary to tolerance or default verification fails.

## Method

Solve the dual first-order problem per rank by fitting subgradients on zero entries with bounded least squares. Use the projected residual for a simultaneous descent direction, then a deterministic backtracking search with the Cayley transform. Preserve the exp-175 loaders and run the default official chemistry verifier on any improved candidate. Check all Gram products before verification.

## Status

2026-12-22 preregistered.
