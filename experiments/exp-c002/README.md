---
id: exp-c002
title: GPU shape scan for smaller chemistry factorizations with gradual 7-bit quantization
task: dfthcsos
status: done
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

## Result 2: B = 63 at these ranks is too small

[`shape_scan.py`](shape_scan.py) fits `u` and `w` jointly by L-BFGS in float64, then freezes angles to the 7-bit grid in stages and refits the rest after each stage. Only `error_2` is optimized. Each shape got 10 minutes of fitting and about 4 minutes of quantization on one Kaggle T4. Raw values: [`gpu_scan.json`](gpu_scan.json).

| R, B, C | Start | Rows | Continuous, mHa | On the 7-bit grid, mHa |
|---|---|---:|---:|---:|
| 9, 127, 45 | parent | 1,219 | 13.0 | 86.0 |
| 22, 63, 19 | parent | 1,462 | 28.9 | 116.8 |
| 9, 95, 45 | parent | 931 | 32.0 | 131.2 |
| 18, 63, 17 | parent | 1,210 | 45.8 | 151.8 |
| 15, 63, 22 | parent | 1,021 | 50.8 | 159.0 |
| 12, 63, 34 | parent | 832 | 57.3 | 186.6 |
| 9, 63, 45 | parent | 643 | 94.9 | 252.6 |
| 9, 63, 45 | random | 643 | 96.3 | 247.5 |

- The gate is 20 mHa. Only the current shape 9, 127, 45 passes with continuous angles.
- 9, 63, 45, the shape that projected to 37.31, stops near 95 mHa from two unrelated starts. That is about five times the gate, so that projection is withdrawn.
- The fits were still falling slowly when they stopped, so these are upper bounds. 22, 63, 19 was at 28.9 mHa and losing about 0.4 mHa per 50 seconds.
- The staged quantizer is weak. On the current shape it goes from 13.0 to 86.0 mHa, while the submitted grid solution has 20.0 mHa. Its grid column does not show what the grid allows.

One-hour CPU fits from [`push_cpu.py`](push_cpu.py) agree ([`cpu_fits.json`](cpu_fits.json)):

| R, B, C | Start | Continuous, mHa | On the 7-bit grid, mHa |
|---|---|---:|---:|
| 9, 63, 55 | parent | 90.9 | 258.5 |
| 9, 63, 45 | parent | 91.2 | 252.1 |
| 9, 63, 45 | random | 96.6 | 240.5 |
| 8, 63, 45 | parent | 114.1 | 277.9 |

Six times more fitting time takes 9, 63, 45 from 94.9 to only 91.2 mHa. Raising C from 45 to 55 changes almost nothing (90.9 mHa), so with 9 groups of 63 the number of leaves is the limit, not the number of columns.

## Result 3: more columns at B = 63 do not reach the gate either

If a structured table keeps the saving seen on the retained one (3,615 against 4,485 for random words), these four shapes would cost about 2% less than the current solution, a score near 34.1. L-BFGS for 25 minutes each on a T4 ([`wide_scan.json`](wide_scan.json)):

| R, B, C | Rows | Continuous, mHa | On the 7-bit grid, mHa |
|---|---:|---:|---:|
| 18, 63, 37 | 1,210 | 26.6 | 118.1 |
| 16, 63, 46 | 1,084 | 29.9 | 129.2 |
| 14, 63, 57 | 958 | 35.1 | 146.6 |
| 12, 63, 73 | 832 | 49.9 | 169.6 |

The error follows the number of leaves (R * B). None is below 20 mHa before rounding.

## Result 4: the submitted table has almost no spare accuracy on the grid

[`grid_descent.py`](grid_descent.py) prices every +-1 and +-2 word change exactly and alternates sweeps with `w` refits ([`grid_descent.json`](grid_descent.json)).

- From the submitted table, keeping its quadrant code: 19.999 to 19.396 mHa in 49 sweeps, then no improving move of this kind is left. `w` alone reaches 19.58 mHa (exp-c001), so new words add about 0.2 mHa.
- From the 86.0 mHa grid point of Result 2, with no code constraint: 38.1 mHa after 40 minutes, still falling slowly. Local moves after a poor rounding do not recover the 20 mHa level.

## Result 5: Gauss-Newton helps a lot, and 22, 63, 19 still misses

The public [negative-results ledger](https://www.kaggle.com/datasets/manwithacat/vqcc-chemistry-negative-results) leaves 22, 63, 19 open (NR-0653, NR-0654): it prices the shape about 7.6% below the current table with loaders of the published quality, and says its own fitter was too weak to settle it. [`lm_fit.py`](lm_fit.py) replaces L-BFGS with Levenberg-Marquardt steps for the fit and the staged rounding, on one T4 per shape ([`lm_fit.json`](lm_fit.json)):

| R, B, C | L-BFGS start, mHa | After LM, mHa | On the 7-bit grid, mHa |
|---|---:|---:|---:|
| 22, 63, 19 | 28.93 | 22.26 (55 minutes) | not run |
| 9, 127, 45 | 13.03 | 12.47 (12 minutes) | 93.2 |

- 22, 63, 19 stalls above the gate before any rounding: the last 10 minutes gained 0.1 mHa. The submitted table sits at 20.0 mHa on the grid at a shape whose continuous fit reaches 12.5, so a new shape needs about 13 mHa. One start only, so this is not a proof that the shape is impossible.
- The staged rounding holds 19.1 mHa with 84% of the angles on the grid and loses everything on the last 16%. Newton steps alone do not fix the rounding.

## Conclusion

No shape tried here is both cheaper than 9, 127, 45 and close to accurate enough. At B = 63 the error follows the leaf count, and adding leaves until the fit reaches about 13 mHa costs more in loaders than the shape saves. Reopen with a fitter that starts from a different basin, or a rounding method that reproduces 20 mHa at 9, 127, 45 from its continuous fit.
