---
id: exp-182
title: Hybrid R24 inverse and M15 public benchmark
task: all
status: running
date: 2026-12-22
---

## Hypothesis

Maoxin123 R24 improves exp-175 on inverse. The accompanying M15 may improve DQI. Reuse exp-175 chemistry because its measured cost is lower than the published bundle value.

## Prediction

Expect Q36 and 59,350–59,365 inverse cost, M15 cost below 305 billion, and local GM 33.77–33.81. Reject any component with mismatched digest, failed verification or no improvement.

## Method

Retrieve individual members from maoxin123/vqcc-open-challenge-33794-bundle via the Kaggle CLI. Check the published SHA-256 for the inverse and compressed M15. Decompress locally. Run official verifiers at defaults. Compare component receipts and package only validated improvements. Preserve upstream attribution, keep artifacts local and do not submit.

## Status

2026-12-22 default verifiers started at 15:19 (DQI, PID 18648) and 15:20 (inverse, PID 11288) local time. Receipts are dqi.json and invsqrt.json. Check out/*.err before packaging.

## Upstream

[Maoxin123 notebook](https://www.kaggle.com/code/maoxin123/qcc-33-795-open-challenge-falsification-ledger) and [Apache-2.0 bundle](https://www.kaggle.com/datasets/maoxin123/vqcc-open-challenge-33794-bundle). See the upstream NOTICE including Syed Asad Ali. These compiled files stay local. No source ownership or prize eligibility is claimed.
