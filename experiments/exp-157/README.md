---
id: exp-157
title: Screen late 2026-12-04 public kernels
task: portfolio
date: 2026-12-05
status: closed_no_go_late_public_screen
---

# exp-157 - late public kernel screen

## Snapshot

The competition kernel list exposed six late 2026-12-04 runs that were not in exp-155's first screen. Each was checked for a new complete portfolio or a materially cheaper component.

## Candidates

- `avazaku/gauge-prox-sign-copy-qrom`: historical V1 score `22.70105`; DQI `414.781B`; chemistry `341.881M`; no current lead.
- `ranjeet258/qcc-final-verified-v31`: NOTICE identifies the Syed source portfolio, but the run reports `inverse rewrites 0` and chemistry `244,297,118.60`, with no new component.
- `mos3santos/quantum-ai-vqcc-33-62344`: invsqrt redraw `648b715b` costs `60,127.76276` versus `19ac00a3` at `60,127.78638`; DQI and chemistry stay unchanged, so the portfolio change is immaterial.
- `kozykappa/vqcc-33-62344-where-the-frontier-is-tight`: exact archive SHA `9654da5b...`; the audit finds 48 never-run invsqrt gates but zero safe deletions and leaves the archive unchanged.
- `jinusun/vqcc-lb-33-62344-slack-step-kink-audit`: exact `19ac00a3` invsqrt, `3fb3bafb` DQI, and `738527f3` chemistry; public score remains `33.62344`.
- `lestep/vqcc-hybrid-v36`: portfolio ranking reports DQI `305.022B`, but the downloaded DQI is the known `3fb3bafb` artifact; no new source or archive hash is present.

## Decision

Close the late public queue. No candidate provides a complete, measured portfolio above **33.62344** or a source-owned DQI near the **253.390B** tie gate. No submission was made from this screen.
