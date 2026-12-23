---
id: exp-f169
title: Verify Apache public frontier components independently
task: portfolio
status: done
date: 2026-12-22
result: dcbbdc96 invsqrt and 7a7c8759f5ae chemistry both pass official verifiers. The inverse improves the retained inverse cost by 0.438%, while the chemistry family is 244109794.95 versus retained 244111283.61. DQI remains the gating component.
---

# exp-f169 - Verify Apache public frontier components independently

## Hypothesis

The Apache public-picks dataset contains exact members from the 33.68331 public composition. Downloading members individually should allow independent verifier checks without retrieving a multi-hundred-megabyte archive.

## Method

Downloaded `circuits/invsqrt/dcbbdc96634a.kmb` and the 15 angle circuits plus `submission.npz` from `manwithacat/vqcc-apache-public-picks`. Ran the official invsqrt and dfthcsos verifiers from this repository.

## Results

### Inverse square root

The exact SHA-256 is `dcbbdc96634a0ad25c53a5d696e6157818a03c4d572cfbb27365ad194400227a`. The official verifier passed a limited screen of x=1 through 20,000 (1,280,000 shots) with Q=36, mean Toffoli count 1,425.9408453125, and score `59864.640625875174`.

This improves the retained exp-163 inverse score `60127.786384860774` by about 0.438%.

### Chemistry

Family `7a7c8759f5ae` passed the official verifier with score `244109794.94660446`, Q=405, and T=12862.0. This is slightly better than the retained exp-163 chemistry score `244111283.61454204`.

### DQI

The dataset's public-picks DQI member is `480869d9e6ed`, but it was not downloaded or accepted because the local retained DQI has a different hash and the full verifier is expensive. This experiment therefore does not claim a complete portfolio score.

## Conclusion

The component hypothesis held. Two independently verified public components are available and improve the retained inverse and chemistry costs. A complete candidate still requires a DQI member with official verifier evidence and a portfolio assembly. The expected gain is small and cannot approach current Top-1 without a materially better DQI.

## Status

2026-12-22: invsqrt and chemistry members downloaded individually and passed official verifiers. No submission made.
