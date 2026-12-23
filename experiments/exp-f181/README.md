---
id: exp-f181
title: Preserve eigenvector assignments during chemistry refit
task: dfthcsos
status: done
result: Default chemistry PASS at 244109794.9458262. Negligible GM change.
date: 2026-12-22
---

## Hypothesis

The large finite-difference jumps in exp-f180 come from changes in the optimal overlap assignment. Restricting the step to preserve close assignment margins may permit a larger reduction.

## Prediction

Expect an assignment change at step 1e-6 but none at 1e-9 in the exp-f180 test direction. Predict at least 1e-8 reduction in effective lambda at Q405 and 12,862 Toffolis.

## Method

Use the same inputs as exp-f180. Diagnose changes for positive and negative steps. Generate alternative assignments by forbidding each assigned edge in turn. Linearize near ties using eigenvector derivatives, optimize within a bounded step and recheck actual assignments and feasibility. Run the default chemistry verifier for a gain above 1e-10.

## Results and conclusion

The positive 1e-6 step changed four matches and the negative step changed none. Neither sign at 1e-9 changed any. The assignment prediction held. The predicted improvement failed. The [default verifier](verifier.log) measured lambda_eff 46.86209255435693 versus 46.862092554506326 in exp-f175. The [estimated GM gain](../../evals/2026-12-22-exp181-refit.json) is under 4e-11. Keep exp-f175 because the change is negligible and the error and gap margins are smaller.

## Reproduction

[Restore exp-f175 inputs](../../module/public-portfolio.md), then run from the repository root.

```powershell
$env:OPENBLAS_NUM_THREADS = "1"
.venv/Scripts/python.exe -m experiments.exp-f181.run
.venv/Scripts/python.exe -I data/verifiers/dfthcsos/verify.py experiments/exp-f181/out/dfthcsos
```

## Status

2026-12-22 closed. See [results](results.json). No submission.
