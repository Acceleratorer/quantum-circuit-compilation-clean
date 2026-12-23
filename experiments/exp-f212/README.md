---
id: exp-f212
title: Independently verify Gatewood 33.83037 composition
task: portfolio
status: planned
date: 2026-12-23
---

## Hypothesis

Gatewood's public `how-to-hit-33-83037-quantum-exact-lab` composition may improve exp-f188 by combining a newer invsqrt hash and the same retained M15 DQI with a lower-cost chemistry family.

## Prediction

All three official verifiers will pass. The composition will improve the local geometric mean over exp-f188's 33.83032818, subject to the exact reported costs and salt behavior.

## Method

Download the public output with Kaggle CLI, extract the 18 portfolio members, run the unmodified official invsqrt, DQI and chemistry verifiers locally, compare hashes and costs against exp-f188, and assemble a receipt. No Kaggle submission.

## Status

2026-12-23 preregistered.
## Results and conclusion

The Gatewood composition improves the retained exp-f188 projection by 0.000003264 GM points. Invsqrt and chemistry both passed the official verifier. The DQI file is byte-identical to exp-f182 M15, so its 102,400-shot PASS receipt and cost are reused. A direct rerun reached the verifier's `reaction_depth` calculation and failed with `MemoryError: bad allocation`, which is recorded explicitly. The composition is promoted as the best local projected candidate, but it has not been submitted to Kaggle.

## Status

2026-12-23 verified composition and promoted locally.
