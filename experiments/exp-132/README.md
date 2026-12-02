---
id: exp-132
title: Submit and verify public 33.40543 frontier archive
task: portfolio
date: 2026-12-02
status: scored_public_frontier_not_top1
result: Kaggle submission 59247233 scored 33.40543; public artifact, below current rank 1
---

# exp-132 — public frontier submission receipt

## Candidate

The validated archive at `tmp/outputs_new/goodpjw/submission.zip` was submitted
after the ZIP member, CRC, and official verifier checks passed. It is the
public `goodpjw2008` artifact lineage, so it is retained as a reproducibility
and score-maintenance record rather than a source-owned prize candidate.

- archive SHA-256: `328d6a5250a22e4d11db3029253ecc4fe5e44d4d9d047572c4a62904c7dba2ad`
- archive size: `151391338` bytes
- Kaggle submission: `59247233`
- status: `COMPLETE`
- public score: `33.40543`
- local verifier geometric mean: `33.354471606759176`

## Component receipt

- Invsqrt: PASS, 36 qubits, score `60145.76913585312`
- DQI: PASS, 900 qubits, score `306423123329.58777`, one observed value error
- Chemistry: PASS, 405 qubits, score `249036082.33492184`
- ZIP: 18 members, CRC/testzip clean

## Decision

The submission is complete and reproducible, but it is not Top 1. The current
public leaderboard leader is `Entangled Team` at `35.16799`, leaving a score
gap of `1.76256`. No further submission should be made from this same public
archive. A Top-1 attempt requires a genuinely lower component, primarily a DQI
construction that clears the current cost gate.
