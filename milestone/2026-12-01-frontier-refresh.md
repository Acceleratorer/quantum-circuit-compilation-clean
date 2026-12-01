# Milestone — 2026-12-01 frontier refresh

## Outcome

- Live rank 1: `35.04794` (Entangled Team).
- Our best completed submission: exp-109, submission `59209086`, score
  `33.40290`; team best `33.40293`.
- Gap to rank 1: `1.64504` points.

## Evidence

- The frontier refresh receipt records the current score gap, archive hash,
  access limitation, and closed public leads:
  [`2026-12-01-frontier-refresh.json`](../evals/2026-12-01-frontier-refresh.json).
- Top-1 archive and submission downloads remain HTTP 403. No private archive
  was inspected or copied.
- The DQI common-R gate remains about `257.362B`; the checked public DQI
  candidates are around `305B` or reuse known frontier circuits.

## Decision

Keep the experiment queue closed. Reopen only for a source-owned generator
with `Q <= 890`, a projected mean T near `<=275k` (preferably `<=257k`), a
multi-salt correctness plan, and reproducible provenance.
