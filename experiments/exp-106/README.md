---
id: exp-106
title: Re-audit public v156 release against the live rank-1 gate
task: portfolio
status: closed_no_go_score_gate
date: 2026-12-01
tests: Kaggle leaderboard; public source archive; source-owned DQI receipt
---

# exp-106 — public v156 release audit

This was a deliberately bounded check of the public v156 release referenced by
the top-team notebook. It was not submitted. The notebook output and the
generator archives were downloaded for comparison, while the source-owned
resource result is taken from the existing exp-101 receipt.

## Evidence

- Live rank 1 at the check: `34.95734`, team `Cat with 2 Qubits`.
- Public notebook: `dziyanavalenta/31-45-every-circuit-generated-submission`.
- Public v156 DQI source archive: SHA-256
  `55da8b50e5b20a76e196d297391482a4864f1527f42360322f9139b04a297783`.
- Source-owned v156 DQI circuit: SHA-256
  `1abd01dedaeaad13194426261b221691268e7b88b53c5817eaf8e8d45c5e2912`.
- Source-owned v156 DQI screen: Q=890, native mean T=`359300.734`,
  common-R verifier bill=`339035243514`.
- Current tie gate: `257362135701.191`; the DQI bill is `31.7347%` above it.

The public notebook's title score (`31.45`) is therefore not a credible
rank-1 candidate. The downloaded archive was not used as a build input and no
submission was made.

## Reproduction note

The three public generator archives do not run directly on Windows: the DQI
package imports Linux-only `fcntl`, the chemistry package uses
`os.sched_getaffinity`, and the ISR package contains a path-escaped JSON
configuration. These are environment issues, not evidence of a better circuit.
The existing Kaggle Linux source screen already measures the decisive DQI cost,
so launching another private kernel for this release would not clear the gate.

## Decision

Close this lead. Reopen only with a new source-owned DQI construction that
screens near or below `257.362B` before packaging or submitting a portfolio.
