---
id: exp-f204
title: Optimize alternative splits for streamed address products
task: dfthcsos
status: done
result: 3699 CCX per pass, all loaders below 300, Q405.
date: 2026-12-23
---

## Hypothesis

Exp-f201 fixes the low basis for split products. Any two independent linear combinations of the two original low factors also suffice when the paired high coefficients are transformed accordingly. Dynamic programming can choose the cheapest sequence.

## Prediction

Save at least eight CCX across the four loaders relative to 3716 at Q405. Target local GM above 33.015.

## Method

Enumerate the six ordered bases of each two-dimensional low span. Allow a one-product direct step or a two-product split. Assign the high-high term to the first split product. Correct low-only residuals in the final batch. Optimize encoding transitions with shortest paths and reorder independent emissions in each block. Apply the same full XOR, phase, probe, verifier and archive gates as exp-f201.

## Results and conclusion

Both predictions held. [Checks](checks.json) show zero discrepancies on 658,260 alternate probes. All 15 [symbolic value and phase proofs](proofs.json) passed. The [official chemistry report](verifier.log) passed with 78,016 shots and cost 262,291,818.24. See the [portfolio projection](results.json) for component hashes and score.

| Loader | Exp-f201 | Exp-f204 |
|---|---:|---:|
| 1 | 299 | 296 |
| 5 | 293 | 292 |
| 7 | 304 | 295 |
| 11 | 299 | 295 |

The [planner](build.py) optimizes over subsets of each block and the four-wire encoding at each step. For a split with low functions c and d and high combinations X and Y, emit (X XOR c)Y and Xd. The product XY differs from the original high product by a linear function. Apply that function with CX and defer the original low product to the final batch. [Tests](../../tests/test_product_splits.py) exercise all six ordered bases.

The transition graph has diameter three. A path costing more than four above the cheapest for the same subset cannot improve the next step. The search keeps split halves adjacent and retains exp-f201 as fallback. It does not establish a global minimum.

## Reproduction

Use the [restore instructions](../../module/public-portfolio.md) and exp-f201 compiler. Source credits remain Maoxin123, Moran Zavdi and the exp-f188 inverse authors. After building, run the default chemistry verifier and assemble.py. No submission.

## Status

2026-12-23 verified and packaged locally.
