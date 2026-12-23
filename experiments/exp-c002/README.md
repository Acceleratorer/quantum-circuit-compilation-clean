---
id: exp-c002
title: GPU shape scan for smaller chemistry factorizations with gradual 7-bit quantization
task: dfthcsos
status: running
date: 2026-12-23
---

## Question

Can a factorization with fewer leaves per group (B about 63) stay under the 20 mHa `error_2` gate on the 7-bit grid, and is its loader cheap enough to beat the leader (37.20466 on 2026-12-23)?

## Why the shape, not C = 44

[exp-c001](../exp-c001/README.md) closed `lambda_eff`, so only T * Q is left. C = 44 saves 81 of 12,862 Toffolis per shot. The joint `u` and `w` fit at C = 44 was already done in [exp-237](../exp-237/README.md): 17.66 mHa continuous, 47.99 mHa after rounding, 44.38 mHa after refitting `w`.

Loader budget per pass, from the official cost model with `lambda_eff` = 46.8625, J = 5 and the other two tasks unchanged:

| R, B, C (brot 7) | Heuristic T | Q | Budget to tie our 33.885 | Budget to tie 37.205 | Score at 3,220 |
|---|---:|---:|---:|---:|---:|
| 9, 127, 45 (retained) | 6,422 | 405 | 3,220 | 1,647 | 33.88 |
| 9, 95, 45 | 5,548 | 405 | 3,657 | 2,084 | 34.69 |
| 9, 63, 45 | 4,649 | 386 | 4,423 | 2,773 | 36.18 |
| 12, 63, 34 | 4,662 | 386 | 4,416 | 2,767 | 36.16 |
| 15, 63, 22 | 4,287 | 386 | 4,604 | 2,954 | 36.58 |
| 18, 63, 17 | 4,171 | 387 | 4,645 | 2,999 | 36.68 |
| 22, 63, 19 | 4,710 | 387 | 4,375 | 2,729 | 36.08 |

These are conditional budgets, not achieved scores. brot 8 raises Q to about 662 and loses.

Earlier fits of 22, 63, 19 ([exp-245](../exp-245/README.md), [exp-282](../exp-282/README.md) to [exp-290](../exp-290/README.md)) ran for minutes on two CPU threads and were still improving when they stopped.

## Runs

Both are private Kaggle kernels.

- [`shape_scan.py`](shape_scan.py), 2 x T4: joint L-BFGS fit in float64, 10 minutes per shape. It then freezes angles to the 7-bit grid in stages and refits the rest after each stage. The 9, 127, 45 run is the control.
- [`loader_scaling.py`](loader_scaling.py), CPU: loader CCX per pass for random 7-bit tables with fewer rows, with exact replay. The retained table is the control (3,612 in exp-234).

Only `error_2` is optimized here. One-body rows, `W`, `lambda_eff` and real loaders come after a shape passes.
