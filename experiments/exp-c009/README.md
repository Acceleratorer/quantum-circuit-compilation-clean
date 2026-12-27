---
id: exp-c009
title: Public inverse 9471ca02 and chemistry 31f132eb under our two DQI files
task: portfolio
status: done
date: 2026-12-27
---

## Question

On 2026-12-27 the public best moved to about 33.9826. Do its cheaper inverse and chemistry files pass the official verifiers, and do they give a new team best and final pair with our two DQI files?

## Sources

- invsqrt `9471ca02`: kalidenaiarys/vqcc-shared-products-and-affine-reduction (Kaliden Aiarys).
- chemistry `31f132eb` and its 15 loaders: kozykappa/vqcc-early-phase-shared-xor (Kydyrbek Kozykorpesh). It costs the same as the `2378a99e` set in the public manifest, whose notebook had been renamed and could not be attached.

## Verification (private Kaggle CPU kernels, unmodified official verifiers)

| file | kernel | result |
|---|---|---|
| invsqrt `9471ca02` | accelra/qcc-frontier-invsqrt-9471ca0257e2 | PASS on 200,540,928 shots. Cost 58,537.84 (ours: 58,583.97). Toffoli 1,387.00, Q 36, 33 rotations, worst error/tol 0.998744 |
| chemistry `31f132eb` + 15 loaders | accelra/qcc-frontier-chemistry-31f132eb15e6 | PASS. Cost 243,616,337.10 (ours: 243,730,211.98). λ_eff 46.86209, T 12,836, Q 405 |

## Bundles

[`combine.py`](combine.py) puts the verified members of each kernel's `candidate.zip` into the base bundle, with the DQI file from a given zip, and checks every member hash.

| zip | DQI | SHA-256 | submission | public |
|---|---|---|---|---|
| c009-copy | 84a27bda (clean public draw) | `d90a265d…` | 60571362 | **33.98240**, new team best (rank 617 of 5,826) |
| c009-orig | a2171054 (own private draw) | `7ce110fd…` | 60571377 | 33.81110: below projection, as with the same DQI file in 60505317. Its private draw is independent |

Projection on a clean DQI draw: 33.98240. The previous team best was 33.98158 (60550537, exp336).

c009-copy is now the base bundle in `scripts/frontier_baseline.json`.

## Final pair

Select **60571362 + 60571377** on the Submissions page (replacing 60505016 + 60505317). Expected gain: about +0.014 on either draw.

The rank fell from 461 to 617 even though the score rose: many teams submit the public bundle. Rank 285 was 33.98731 at the time of scoring.
