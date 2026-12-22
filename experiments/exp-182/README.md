---
id: exp-182
title: Hybrid R24 inverse and M15 public benchmark
task: all
status: planned
date: 2026-12-22
---

## Hypothesis

Maoxin123 R24 improves exp-175 on inverse. The accompanying M15 may improve DQI. Reuse exp-175 chemistry because its measured cost is lower than the published bundle value.

## Prediction

Expect Q36 and 59,350–59,365 inverse cost, M15 cost below 305 billion, and local GM 33.77–33.81. Reject any component with mismatched digest, failed verification or no improvement.

## Method

Retrieve individual members from maoxin123/vqcc-open-challenge-33794-bundle via the Kaggle CLI. Check the published SHA-256 for the inverse and compressed M15. Decompress locally. Run official verifiers at defaults. Compare component receipts and package only validated improvements. Preserve upstream attribution, keep artifacts local and do not submit.
 
## Status

2026-12-22 preregistered.
