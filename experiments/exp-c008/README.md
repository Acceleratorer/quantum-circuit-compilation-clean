---
id: exp-c008
title: Public inverse 6e067667 and chemistry 91462ab8 under our two DQI files
task: portfolio
status: done
date: 2026-12-26
---

## Question

The public best moved to 33.96825 on 2026-12-26. It uses a new inverse and a new chemistry table. Do both files pass the official verifiers? Does putting them next to our two DQI files give a new team best and a new final pair?

## Sources

- The bundle in kozykappa/vqcc-33-96825-shared-xor-chemistry-refit (its zip has SHA-256 `e02d56e1…`). It contains:
  - invsqrt `6e067667`. This is Atakan Aldemir's V6 "early carry residency": on the b666 path, when b86 = b681, the first carry is kept and not recomputed. That saves 1/8 Toffoli per shot. It stacks on Kydyrbek Kozykorpesh's parity carry reuse (4638f8b9), which saves 1/4.
  - chemistry: 15 loaders with 3,210 CCX per pass (Kirill Tymchishin V27) and the refit table `91462ab8`.
- Diff against our 064a11bf: 386 added lines in 6 hunks, at lines 21664–22685, which are the two conditional adders.

## Verification (private Kaggle CPU kernels, unmodified official verifiers)

| file | kernel | result |
|---|---|---|
| invsqrt `6e067667` | accelra/qcc-frontier-invsqrt-6e0676676da0 | PASS on 200,540,928 shots. Cost 58,583.97 (ours: 58,597.44). Toffoli 1,388.28, Q 36, 33 rotations, worst error/tol 0.998744 |
| chemistry `91462ab8` + 15 loaders | accelra/qcc-frontier-chemistry-91462ab8950c | PASS. Cost 243,730,211.98 (ours: 243,995,920.05). λ_eff 46.86209, T 12,842, Q 405 |

## Bundles

[`combine.py`](combine.py) builds them. It replaces `invsqrt.kmb` and all 16 `dfthcsos/` files of the base bundle with the verified files, then checks every member hash.

| zip | DQI | SHA-256 | submission | public |
|---|---|---|---|---|
| c008-copy | 84a27bda (clean public draw) | `311018d9…` | 60505016 | **33.96819**, new team best (rank 461 of 5,723) |
| c008-orig | a2171054 (own private draw) | `8926b0fe…` | 60505317 | 33.79697: the same four failed public shots as 60474855, as expected. Its private draw is independent |

Projection: 33.95324 × (58,597.44/58,583.97)^(1/3) × (243,995,920/243,730,212)^(1/3) ≈ **33.96817** on a clean DQI draw.

`scripts/frontier.py promote` made c008-copy the base bundle. `frontier_baseline.json` now pins invsqrt 6e067667 at 58,583.97 and chemistry 91462ab8 at 243,730,211.98.

## Final pair

Select **60505016 + 60505317** on the Submissions page (replacing 60474855 + 60476635). They use two different DQI files, so each gets its own private draw. Expected gain over the old pair: about +0.015 on either draw.
