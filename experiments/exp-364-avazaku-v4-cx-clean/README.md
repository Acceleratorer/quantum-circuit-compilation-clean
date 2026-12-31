---
id: exp-364
title: V4 portfolio with CX-clean chemistry loaders
task: portfolio
status: scored
date: 2026-12-31
result: Kaggle ref 60773620 completed at 34.03365.
---

# Exp-364 — V4 portfolio with CX-clean chemistry loaders

## Candidate provenance

The candidate comes from [Avazaku's CX Cancellation Across 12,839 Gates](https://www.kaggle.com/code/avazaku/cx-cancellation-across-12-839-gates), run at 2026-12-31 13:50:41 UTC. The notebook pins Atakan Aldemir V4 output version `390960633` and V20 output version `390947984`. Its NOTICE identifies the source portfolio and Apache-2.0 licensing.

The 18-member candidate archive has SHA-256 `d3e4d4cf749f30a4073b5940f928081d10466010dcaeace1731f0dc13e4cfd38`. A local CRC check passed and all member hashes matched Avazaku's receipt. It carries InvSqrt `1cfa2a72`, DQI `0ace79af`, and the V4 chemistry weight file `0fd9ad9c`; the 15 chemistry loaders use the CX-clean rewrite.

## Verification evidence

The source receipt reports official chemistry PASS on 78,016 shots, including a repeat with the V4 weights. It records 405 qubits, 12,798 Toffolis, and the same chemistry score as V4 (`242,895,129.74086997`), while reducing loader instructions from 782,123 to 471,763. The rewrite does not reduce paid Toffolis. InvSqrt and DQI are the exact V4 component hashes. Kaggle later confirmed this exact submitted archive at 34.03365; the local full-archive verifier was not rerun.

## Account submission

Submitted the exact archive to `google-verifiable-quantum-circuit-compilation` as Kaggle ref **60773620**. Kaggle status is **COMPLETE**, public score **34.03365**. This is **+0.00022** over the team's prior confirmed 34.03343 result (ref 60762741). The archive is a credited public reproduction, not an original-circuit claim.

See the [submission-time receipt](../../evals/2026-12-31-exp364-avazaku-v4-cx-clean.json), [final score receipt](../../evals/2026-12-31-exp364-final-score.json), and [run log](../../log/2026-12-31-exp364-final-score.md).
