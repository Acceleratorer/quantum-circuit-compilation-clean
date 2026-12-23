---
id: exp-215
title: Rebuild frozen DQI with official Kaggle verifier
task: dqi
status: planned
date: 2026-12-23
---

## Hypothesis
The checked-in frozen DQI entry can be rebuilt byte-for-byte from the current official Kaggle verifier inputs on this host. Reproducing the incumbent is a prerequisite for testing any structural option safely.

## Prediction
The build will either reproduce the known DQI hash `a245d193...` or fail due to the platform-specific Linux sandbox/runtime dependency. If it reproduces, an official 102,400-shot verifier run will pass with the incumbent cost near 304.626B.

## Method
Use `src/dqi/qv2_m4/kit/rebuild.py` with the Kaggle-downloaded official directory, the local quantum Python runtime if available, and a fresh output directory. Preserve full stdout/stderr and run the official DQI verifier on the resulting `dqi.kmb`. No Kaggle submission.

## Status
2026-12-23 preregistered. Runtime capability check next.
