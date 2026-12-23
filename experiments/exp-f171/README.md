---
id: exp-f171
title: Verify best public DQI manifest candidate
task: dqi
status: done
date: 2026-12-22
result: Manifest-best DQI 52c16613d889 passes 102400 shots with zero errors at cost 304972132671.94635. It improves the verified public portfolio to projected GM 33.68307886.
---

# exp-f171 - Verify best public DQI manifest candidate

## Hypothesis

The Apache public-picks manifest's lowest-cost DQI row, `52c16613d889`, is a real verifier-passing circuit and improves the complete public portfolio over `480869d9e6ed`.

## Method

Downloaded `circuits/dqi/52c16613d889.kmb` individually from `manwithacat/vqcc-apache-public-picks`. Ran the repository's official DQI verifier with the full default 102,400-shot configuration.

## Results

The circuit passed with SHA-256 `52c16613d889092c5937286a5695a327f1a294c956f85ae341ce6ffb4e54c340`, Q=900, mean Toffoli count `316059.180078125`, score `304972132671.94635`, 102,400 verified shots, 0 value errors, and 0 phase errors.

The prior public DQI member in exp-f170 scored `304980703516.5587`. Combining this DQI with the limited-range `dcbbdc96` inverse (x through 20,000) and `7a7c8759f5ae` chemistry family gives geometric mean **33.68307886354293** using the official reference costs.

## Conclusion

The hypothesis held. This is the best DQI member found in the public manifest and is now independently verified. It remains a public borrowed component, so it is not evidence of a source-owned Top-1 submission. The remaining gap to the current public Top 1 is still large and cannot be closed by this micro-uplift.

## Status

2026-12-22: downloaded and full-verified. No Kaggle submission made.
