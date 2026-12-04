---
id: exp-154
title: Submit Goodpjw one-norm-kink chemistry micro-uplift
task: portfolio
date: 2026-12-04
status: complete
---

# exp-154 — public 33.62344 submission

## Result

- Kaggle submission: `59352707`
- Terminal status: `COMPLETE`
- Public score: **33.62344**
- Accelra public rank in the latest snapshot: **170 / 4,124**
- Live rank-1 reference: **35.26648**
- Gap to rank 1: **1.64304** points
- Improvement over exp-151 (`33.62341`): **+0.00003**

## Artifact and verification

- Archive: `tmp/goodpjw_3362344/submission.zip`
- Archive SHA-256: `ca988e389a52ba5ec025bc71ed685b0aee5162b3dc7cdf59a3a62fc095c7e790`
- Members: 18; ZIP CRC and official verifier receipts passed.
- Local verifier geometric mean: `33.5721339`.
- Public kernel expected score: `33.62344`.
- DQI: `306,423,123,329.59` (`3fb3bafb`), with `1 + 0` failed shots in the default local verifier run.
- Invsqrt: `60,127.7864` (`19ac00a3`).
- Chemistry: `244,296,642.57` after the weight refit.

The archive is a public compiled-circuit portfolio assembled from the Goodpjw/Aaron/Konrad public artifacts. It is retained as a measured leaderboard baseline and does not establish source-owned Top-1 eligibility.

## Decision

Keep `33.62344` as the measured baseline. Do not spend further submissions on chemistry micro-variants: the observed gain is only `0.00003`, while the remaining rank-1 gap is `1.64304`. A new submission requires a complete archive, official verifier receipts, and a material measured improvement, preferably from a DQI or width breakthrough.
