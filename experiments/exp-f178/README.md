---
id: exp-f178
title: Pairwise orthogonal rotations of chemistry weights
task: dfthcsos
date: 2026-12-22
status: done
result: No improving rotation among 8,910 column pairs.
---

## Hypothesis

Right multiplication of W and H2_I by a common orthogonal matrix per rank preserves all Gram products used for reconstruction, while the sum of squared column L1 norms may decrease. This complements loader work without changing the angle circuits.

## Prediction

At Q405 and 12,862 Toffolis, expect at least 0.001 lower Lambda than exp-f175 and an improvement of at least 0.00001 in projected GM. Reject if the official verifier fails or the cost does not improve.

## Method

Pin exp-f175 input hashes. For each of 9 ranks examine all 990 pairs of the 45 columns. Evaluate every breakpoint of the pair objective in a quarter turn. Apply strictly improving rotations in deterministic order for up to five sweeps. Record the full Gram residual and copy the original 15 loaders unchanged. Verify any improving candidate with the default chemistry verifier. If no pair improves, record the best achievable pair gain and stop.

## Results and conclusion

Every pair was tested at all zero crossings. The two-body term stayed at 268.5424994593961. Reject the pairwise prediction. No changed circuit or factorization needed verification.

## Reproduction

[Restore exp-f175 inputs](../../module/public-portfolio.md), then run from the repository root.

```powershell
$env:OPENBLAS_NUM_THREADS = "1"
.venv/Scripts/python.exe -m experiments.exp-f178.run
```

## Status

2026-12-22 closed. See [results](results.json). No submission.
