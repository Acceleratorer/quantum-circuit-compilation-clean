---
id: exp-134
title: Audit public 33.40544 archive refresh
task: portfolio
date: 2026-12-02
status: closed_no_go_dqi_gate
result: public 33.40544 refresh is reproducible, but its DQI remains 306.423B versus the 257.362B rank-1 gate
tests: tests/test_exp134_public_refresh.py
---

# exp-134 — public 33.40544 archive refresh

## Finding

The public `aiokajima/quantum-goodpjw-3340544-reproduction-public` output is a
complete 18-member archive. Its receipt reports the same 900-qubit DQI family
as exp-132 (`3fb3...`), with DQI score `306,423,123,329.58777`, invsqrt
`60,145.76913585312`, and chemistry `249,035,835.81753036`. The public board
score is `33.40544`, a tiny chemistry refresh over the retained `33.40543`
archive.

This DQI is `19.08%` above the current common-R rank-1 gate
`257,362,135,701.191`, so the archive cannot be a Top-1 candidate. No Kaggle
submission was made and no quota was spent.

## Evidence

| Component | Q | Verified score | SHA-256 prefix | Status |
|---|---:|---:|---|---|
| DQI | 900 | 306423123329.58777 | `3fb3bafb` | PASS, 1 observed value error |
| Invsqrt | 36 | 60145.76913585312 | `4c903fac` | PASS |
| Chemistry | 405 | 249035835.81753036 | `33cf4f88` | PASS |

Source archive: `aiokajima/quantum-goodpjw-3340544-reproduction-public`.
Archive SHA-256: `067bf857d46979d1a6a807c4a1c5ead177679b807b17d4db4e00c911a4eb046d`.

## Decision

`CLOSED_NO_GO_DQI_GATE`. Keep this as a public reproducibility benchmark. A
future submission needs a measured source-owned DQI at or below the gate.
