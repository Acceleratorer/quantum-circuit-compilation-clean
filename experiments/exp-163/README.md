---
id: exp-163
title: Public chemistry refit hybrid submission
task: portfolio
date: 2026-12-10
status: completed_public_uplift
---

# exp-163 - Public chemistry refit hybrid

## Result

Submission `59650937` completed with public score **33.63197** on 2026-12-10.
This improves the retained `33.62521` submission by `0.00676` points.

The archive was assembled from the verified `0af13d33` DQI and `19ac00a3`
inverse square root files, plus the public chemistry refit released by
`yiyanghhh/vqcc-kink-33-63200` / `abhirupdas10`. The archive passed ZIP CRC and
member hash checks before submission.

## Local evidence

| component | local score | qubits | evidence |
|---|---:|---:|---|
| inverse square root `19ac00a3` | 60,127.786384860774 | 36 | reused official receipt |
| DQI `0af13d33` | 305,026,837,208.251 | 900 | official verifier, 102,400 shots, 0 value / 0 phase errors |
| chemistry refit | 244,111,283.61454204 | 405 | official verifier, 15 loaders, 10-angle-Toffoli reduction |

The derived local geometric mean is `33.63179050489415`; Kaggle's public draw
returned `33.63197`.

## Decision

Keep this as the current public reference archive. It is not source-owned
Top-1 evidence because the chemistry files come from a public compiled-kernel
output. Do not claim rank 1 until the leaderboard confirms it. The source-owned
DQI gate remains approximately `259B`, while the retained DQI is approximately
`305B`.
