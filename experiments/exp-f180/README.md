---
id: exp-f180
title: Constrained H2_I refit at fixed angle words
task: dfthcsos
date: 2026-12-22
status: done
result: H2_I-only optimization stalled near an assignment change.
---

## Hypothesis

Changing only H2_I leaves all two-body factors and loader costs unchanged. A constrained step may reduce lambda_eff while keeping the one-body reconstruction within tolerance.

## Prediction

At Q405 and 12862 Toffolis, expect at least 0.000001 lower lambda_eff and positive projected GM change. Reject if no feasible improvement survives the default verifier.

## Method

Use exp-f175 arrays and official fixed shifts. Recompute the 76-dimensional one-body eigensystem and assignment at each step, differentiate through the eigenvalues, and minimize the squared effective lambda with an inequality on the squared one-body error. Check gradients by finite differences. Keep the original loader bytes and validate the best feasible improvement with the default verifier.

## Results and conclusion

The calculated effective lambda fell by only 2.71e-12, below the 1e-10 numerical screen. The prediction failed. The error derivative varied sharply between steps 1e-6 and 1e-9. We checked the smooth objective and gap at 1e-6 and the error at 1e-10, then tested assignment stability in exp-f181.

## Reproduction

[Restore exp-f175 inputs](../../module/public-portfolio.md), then run from the repository root.

```powershell
$env:OPENBLAS_NUM_THREADS = "1"
.venv/Scripts/python.exe -m experiments.exp-f180.run
```

## Status

2026-12-22 closed. See [results](results.json). No submission.
