---
id: exp-114
title: December public lead provenance and score refresh
task: portfolio
tests: tests/test_exp114_public_leads.py
status: closed_no_go_provenance_and_score_gate
result: no new eligible source-owned Top-1 candidate
---

# exp-114 — December public lead refresh

The Kaggle CLI leaderboard refreshed rank 1 at **35.08412**.  Our best
completed submission remains **33.40290/33.40293**.

The newest plausible public leads were checked using receipts and verifier
metadata only:

- `junmiaotiao/qcc-portfolio-assembly` reports a 30.45905 local GM, but its
  own manifest says the DQI and all chemistry files are harvested from
  `goodpjw2008/qcc-shorter-chemistry-loaders-lb-33-40294`; it is not a new
  source-owned generator.
- `atakanaldemir/qcc-cost-surface-and-phase-checks` matches an upstream ZIP and
  reports DQI **306.423B**, `Q=900`, one value error; it is above the current
  DQI gate and not a new source path.
- `varianceofx/vqcc-36-qubit-chemistry-refit` is a chemistry-only refit.  Its
  receipt has no DQI breakthrough and does not close the DQI gate.
- `goodpjw`'s 13,106-T screen is still waiting on an upstream 13,106-T source;
  the downloaded status says the available source is still 13,108 T.

No compiled public archive was used as a build input, no private kernel was
launched, and no submission was made.

## Decision

`CLOSED_NO_GO_PROVENANCE_AND_SCORE_GATE`.  Keep the source-owned gate closed
until a new generator provides a measured DQI reduction near the 57,861-T
requirement.
