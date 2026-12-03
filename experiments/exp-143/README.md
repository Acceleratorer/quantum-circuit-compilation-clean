---
id: exp-143
title: Audit Apache public-circuit dataset
task: portfolio screen
date: 2026-12-03
status: closed_no_go_score_gate
---

# exp-143 — Apache public-circuit dataset audit

## Evidence

- Dataset: `manwithacat/vqcc-apache-public-circuits`, Apache-2.0.
- The CLI catalog contains 10,469 files. Only `manifest.csv`, `vqcc_picks.py`, the file catalog, and the notice were downloaded; the circuit payloads were not downloaded or executed.
- The manifest has 824 rows. Its best DQI is SHA-256 `3fb3bafb43fe78f55c2d3f8b8ca996dd20738f177992cef3fca227b481ffcc0f`, Q=900, with local zero-failure cost `305,022,264,877.43475`.
- The derived source-owned tie gate is `255,525,221,514.835`; the DQI pick is `19.3707%` above it.
- The helper's best-task projection is `33.6231664294848` GM. This is a local projection, not a Kaggle score.

## Decision

`CLOSED_NO_GO_SCORE_GATE`. The dataset is useful for attribution and frontier tracking, but its best DQI does not clear the static gate and has no source-owned rebuild recipe. No archive was built and no submission quota was used.
