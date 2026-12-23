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

## Result 1: small tables have cheap loaders, whatever the words are

[`loader_scaling.py`](loader_scaling.py) compiles all 15 J = 5 loaders for uniformly random 7-bit tables with the Apache-2.0 ThemBones compiler from the public BLTC kit (seed 0, effort 4). Every circuit counted here passes the kit's exact replay, both directions and phases. The official simulator has not been run on them. Raw table: [`loader_scaling.json`](loader_scaling.json).

| Rows (N + R*B) | R*B | Best low bits | CCX per pass |
|---:|---:|---:|---:|
| 517 | 441 | 3 | 2,490 |
| 643 | 567 | 3 | 2,731 |
| 832 | 756 | 4 | 3,926 |
| 1,021 | 945 | 4 | 4,231 |
| 1,219 | 1,143 | 4 | 4,485 |
| 1,219, retained table | 1,143 | 4 | 3,615 |

Three low bits is the cheap setting, and its caches fit under the 128-qubit cap at 643 rows but not at 832. So shapes with R * B up to about 640 are the target, and the larger shapes in the budget table above are not worth fitting without a structured table.

Projected scores with these loaders, `lambda_eff` = 46.8625 and the other tasks unchanged. The 580-row loader is interpolated:

| R, B, C | Loader | Projected score |
|---|---:|---:|
| 9, 63, 55 | 2,731 | 36.71 |
| 9, 63, 45 | 2,731 | 37.31 |
| 8, 63, 45 | about 2,610 | 37.92 |
| 7, 63, 45 | 2,490 | 38.54 |

These need a factorization that passes both 20 mHa gates on the 7-bit grid. None exists yet.

The first loader run is discarded: it read the competition's sample `submission.npz` as the control, and it replayed tables under 1,025 rows with 11 address bits instead of 10.

## Result 2: accuracy (running)

[`shape_scan.py`](shape_scan.py) fits `u` and `w` jointly by L-BFGS in float64. It then freezes angles to the 7-bit grid in stages and refits the rest after each stage. Only `error_2` is optimized; one-body rows, `W` and `lambda_eff` come later.

- GPU kernel `accelra/qcc-exp-c002-shape-scan` version 2: the original shape list, 10 minutes per shape, with 9, 127, 45 as the control.
- CPU kernels from [`push_cpu.py`](push_cpu.py), one hour of fitting each: 9, 63, 45 (parent and random starts), 9, 63, 55 and 8, 63, 45.
