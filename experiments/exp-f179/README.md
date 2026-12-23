---
id: exp-f179
title: Simultaneous chemistry column rotations
task: dfthcsos
date: 2026-12-22
status: done
result: No joint descent found in nine ranks.
---

## Hypothesis

Although exp-f178 found no improving pair rotation, a joint rotation may descend by cancelling changes on zero weights. The one-sided derivative is piecewise linear in a skew-symmetric generator.

## Prediction

At Q405 and 12,862 Toffolis, predict a negative directional derivative below -0.00001 in at least one rank and positive measured GM gain. Reject if all ranks are stationary to tolerance or default verification fails.

## Method

Solve the dual first-order problem per rank by fitting subgradients on zero entries with bounded least squares. Use the projected residual for a simultaneous descent direction, then a deterministic backtracking search with the Cayley transform. Preserve the exp-f175 loaders and run the default official chemistry verifier on any improved candidate. Check all Gram products before verification.

## Results and conclusion

The largest residual norm was 7.43e-8. For a unit Frobenius-norm generator this bounds the magnitude of possible first-order descent in that rank, since the directional derivative dominates every subgradient pairing. The prediction failed. This local test does not rule out finite joint changes.

## Reproduction

[Restore exp-f175 inputs](../../module/public-portfolio.md), then run from the repository root.

```powershell
$env:OPENBLAS_NUM_THREADS = "1"
.venv/Scripts/python.exe -m experiments.exp-f179.run
```

## Status

2026-12-22 closed. See [results](results.json). No submission.
