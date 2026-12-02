---
id: exp-127
title: Audit prvsiyan verifier-guided public portfolio
task: portfolio
date: 2026-12-02
status: closed_no_go_known_components
---

# exp-127 — prvsiyan public portfolio audit

The latest public kernel output was downloaded and verified locally. Its
archive is a clean assembly of already-known public components; the receipt
contains no new source-owned DQI construction.

## Evidence

- kernel: `prvsiyan/verifier-guided-quantum-circuit-optimization`
- archive SHA-256: `450b08e39978378cdd4cdbf79c21e624f6e8c0556ef0b0632f00c22d0ac4dd88`
- official checks: all three tasks PASS
- DQI: Q=900, mean Toffoli ≈316111, one to two value errors in the salt draws
- invsqrt: Q=36, cost ≈60145.769
- chemistry: Q=405, cost ≈249036082
- archive geometric mean: `33.35447160944746`
- current rank 1: `35.08412`

The receipt identifies the DQI member as the known `3fb3bafb...` artifact and
selects known public chemistry/invsqrt members. It is useful as a reproducible
frontier audit, but supplies no eligible resource path toward Top 1.

## Decision

Close without copying the archive into the source-owned build and without a
submission. Keep the artifact in Kaggle staging for provenance only.
