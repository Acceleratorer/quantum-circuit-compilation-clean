---
id: exp-212
title: Independently verify Gatewood 33.83037 composition
task: portfolio
status: planned
date: 2026-12-23
---

## Hypothesis

Gatewood's public `how-to-hit-33-83037-quantum-exact-lab` composition may improve exp-188 by combining a newer invsqrt hash and the same retained M15 DQI with a lower-cost chemistry family.

## Prediction

All three official verifiers will pass. The composition will improve the local geometric mean over exp-188's 33.83032818, subject to the exact reported costs and salt behavior.

## Method

Download the public output with Kaggle CLI, extract the 18 portfolio members, run the unmodified official invsqrt, DQI and chemistry verifiers locally, compare hashes and costs against exp-188, and assemble a receipt. No Kaggle submission.

## Status

2026-12-23 preregistered.
