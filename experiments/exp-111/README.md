---
id: exp-111
title: Public frontier and rank-1 source audit refresh
task: portfolio
date: 2026-12-02
status: closed_no_go_source_and_score_gate
---

# exp-111 — public frontier and rank-1 source audit refresh

This bounded audit refreshed the Kaggle leaderboard and read the newest public
kernels that could plausibly improve the 33.40290 submission.

## Current board

- Rank 1: Entangled Team, **35.08412**.
- Team best: **33.40293** (exp-109; submission 59209086 reads 33.40290).
- Gap: **1.68122** points.

## Public leads checked

- `davidpiln/acc1-one-shared-denominator-for-a-dqi-decoder`: Apache-2.0 design note; it explicitly says it is not a complete decoder. The prior source audit (`exp-098`) already maps its shared scale to QV2 and leaves the optimistic result above the gate and over width.
- `rishabhbafnaiiitd/quantum-circuit-compilation-rank-1-breakthrough`: the notebook extracts a pinned 18-member archive by SHA-256. It does not provide a generator for the extracted DQI, inverse-square-root, or chemistry circuits, so it is not an eligible source-owned candidate. The claimed “rank 1” projections are not official verifier measurements.
- `areebbb/qai-trim-the-loader-tune-the-circuit-33-40294`, `goodpjw2008/qcc-shorter-chemistry-loaders-lb-33-40294`, and `atakanaldemir/qcc-shared-products-and-controlled-refits`: current public chemistry/refit notebooks reuse inherited compiled components and improve chemistry only by small fixed-circuit refits. They do not close the DQI gate.

No downloaded public notebook was executed. No compiled public circuit was used
as a build input. No private kernel or submission was launched.

## Decision

Close the refresh. The next full build remains gated on a source-owned DQI
construction with `Q <= 890` and a measured path toward the approximately
`257.362B` common-R tie gate. The known DQI baseline is `339.035B`; it needs
about `57,861` native T removed before a full build is justified.
