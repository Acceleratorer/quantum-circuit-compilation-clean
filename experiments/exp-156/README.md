---
id: exp-156
title: Submit Arsen DQI replacement against exp-154 baseline
task: portfolio
date: 2026-12-05
status: complete
---

# exp-156 - Arsen DQI replacement

## Result

- Kaggle submission: `59364524`
- Terminal status: `COMPLETE`
- Public score: **33.62309**
- Exp-154 baseline: **33.62344**
- Delta: **-0.00035**
- Current leaderboard snapshot rank 1: **35.26648**
- Current Accelra team row: **rank 175**, score **33.62344**; the new candidate did not replace the team best.

## Artifact and verification

- Archive: `tmp/nicks037_305032/submission.zip`
- Archive SHA-256: `5b779fffaae9f4dd44d0e21a3fbc820836e3450fd997522275d2b1a230a38509`
- Members: 18; ZIP CRC passed.
- DQI: `6faebf1c`, Q=900, cost `305,032,539,778.14545`, value errors `0`, phase errors `0`.
- Invsqrt: `19ac00a3`.
- Chemistry: `738527f3`.
- Local score-equivalent GM: `33.6230728311`.

The DQI replacement passes the official verifier and is cheaper than the retained DQI on this local receipt, but the Kaggle score is lower. Keep exp-154 as the measured baseline and do not resubmit this archive.

## Decision

Close the candidate. The remaining Top-1 gap is **1.64339** points for this submission, so another useful submission requires a material DQI or width breakthrough.
