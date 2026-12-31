---
id: exp-363
title: Public 34.03347 portfolio reproduction
task: portfolio
status: submitted_pending_kaggle_score
date: 2026-12-31
result: Submitted the exact 18-member public archive with hash 733a0ef8... as Kaggle ref 60772056; scoring is pending.
---

# Exp-363 — public 34.03347 portfolio reproduction

## Candidate provenance

The public [Mizeroluckygall v53 output](https://www.kaggle.com/code/mizeroluckygall/quantum-circuits-one-norm-kink-v53-fast)
provides the 18-member archive also described by
[Katsudonchan's verification ledger](https://www.kaggle.com/code/katsudonchan/road-to-259th-34-03347-quantum-public-lab).
The ledger records public submission `60767353` at **34.03347**. The source
credits identify the archive as an unchanged public goodpjw2008 v53 output
under Apache-2.0 and name the circuit authors. No circuit is claimed as our
original work.

The downloaded archive was checked with Python `zipfile`: all 18 member hashes
match the upstream receipt, CRC test passed, and the 93,271,117-byte archive
has SHA-256
`733a0ef8570d3c4b8b95dc46fc486fb213aa4b7ee80628807ac121ca17340f22`. Its
manifest pins InvSqrt `54879dd2`, DQI `0442e3c9`, and Chemistry `31f132eb`.
The public official-verifier receipt records PASS for all three, including
200,540,928 InvSqrt shots, 102,400 DQI shots with zero value/phase errors, and
78,016 Chemistry shots. This receipt is from the public notebook output; no
local verifier was run in this step.

## Account submission

Submitted the exact archive to
`google-verifiable-quantum-circuit-compilation` as Kaggle ref **60772056**.
The message records the archive hash prefix, component hashes, source lineage,
and Apache-2.0 credits. At the last poll, Kaggle reported `PENDING`; no score
is claimed until it completes.

The public archive is only 0.00004 above the account's confirmed 34.03343.
Its DQI was zero-error on one 102,400-shot public verification, but the source
notebook warns that private-salt robustness is not established. This was a
single public-score trial under the user's earlier authorization to submit
the best candidate; it is not a Top-1 result or a source-level DQI breakthrough.

See the [structured receipt](../../evals/2026-12-31-exp363-public-portfolio-reproduction.json)
and [run log](../../log/2026-12-31-exp363-public-portfolio-reproduction.md).
