---
id: exp-f209
title: Search alternate low-product bases for high-wire encoding
task: dfthcsos
status: rejected
date: 2026-12-23
---

## Hypothesis

Exp-f207 encodes the three products (q0,q2), (q1,q2), and (q46,q2). A different triple of low products may reduce encoding switches or make output blocks align with fewer boundaries while preserving the exact XOR contract.

## Prediction

At least one alternate triple will save 3 or more CCX on the four encoded loaders, lowering chemistry below 3494 CCX per pass and projected GM above 33.38. Reject any candidate failing symbolic, phase, alternate-target, or official verification.

## Method

Enumerate triples of pairwise products over low wires {0,1,2,46}. Recompute the linear constraints and compiler switch schedule, retain the best exact candidate, then run the full verifier and portfolio checks. No Kaggle submission.

## Results and conclusion

The exhaustive 20-triple screen found one feasible basis, `(0,2), (1,2), (2,46)`, which is the exp-f207 basis. Every alternate triple failed an exact linear constraint or phase-repair feasibility in at least one of loaders 1, 5, 7 and 11. Since no alternate basis survives the symbolic screen, no verifier build was justified. The retained exp-f207 result is unchanged.

See [results.json](results.json). No Kaggle submission.

## Status

2026-12-23 rejected after exhaustive symbolic screen.
