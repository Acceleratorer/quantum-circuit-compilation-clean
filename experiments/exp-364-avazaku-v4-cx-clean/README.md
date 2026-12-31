---
id: exp-364
title: V4 portfolio with CX-clean chemistry loaders
task: portfolio
status: submitted_pending_kaggle_score
date: 2026-12-31
result: Submitted the 18-member archive as Kaggle ref 60773620; score is pending.
---

# Exp-364 — V4 portfolio with CX-clean chemistry loaders

## Candidate provenance

The candidate comes from [Avazaku's CX Cancellation Across 12,839 Gates](https://www.kaggle.com/code/avazaku/cx-cancellation-across-12-839-gates), run at 2026-12-31 13:50:41 UTC. The notebook pins Atakan Aldemir V4 output version `390960633` and V20 output version `390947984`. Its NOTICE identifies the source portfolio and Apache-2.0 licensing.

The 18-member candidate archive has SHA-256 `d3e4d4cf749f30a4073b5940f928081d10466010dcaeace1731f0dc13e4cfd38`. A local CRC check passed and all member hashes matched Avazaku's receipt. It carries InvSqrt `1cfa2a72`, DQI `0ace79af`, and the V4 chemistry weight file `0fd9ad9c`; the 15 chemistry loaders use the CX-clean rewrite.

## Verification evidence

The source receipt reports official chemistry PASS on 78,016 shots, including a repeat with the V4 weights. It records 405 qubits, 12,798 Toffolis, and the same chemistry score as V4 (`242,895,129.74086997`), while reducing loader instructions from 782,123 to 471,763. The rewrite does not reduce paid Toffolis. InvSqrt and DQI are the exact V4 component hashes; the source's public V4 portfolio is reported at 34.03365. The rewritten archive itself had not been board-scored before this submission.

## Account submission

Submitted the exact archive to `google-verifiable-quantum-circuit-compilation` as Kaggle ref **60773620**. Kaggle reported `PENDING` at the last poll, so no score is claimed yet. The archive is a credited public reproduction, not an original-circuit claim.

See the [structured receipt](../../evals/2026-12-31-exp364-avazaku-v4-cx-clean.json) and [run log](../../log/2026-12-31-exp364-avazaku-v4-cx-clean.md).
