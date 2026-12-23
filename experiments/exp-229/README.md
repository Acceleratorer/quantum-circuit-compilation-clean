---
id: exp-229
title: Measure combinations of encoded chemistry wires
task: dfthcsos
status: pending
date: 2026-12-23
---

[Submission 60327337](submission.json) establishes a separate benchmark for the full XOR specification. The public 33.88501 archives have [alternate-word counterexamples](../exp-226/README.md). Kaggle accepted the upload and had no public score at the first poll.

## Method

Start from the exp-228 basis for the five omitted products. Shuffle the final two output batches with seed 229 plus the loader index. Restore borrowed address wires before measurement. Try retaining subsets of the five products on scratch wires instead of reversing every update.

A measured wire may have a sign that cannot be corrected by Z and CZ on the surviving wires. Search for an XOR of scratch wires whose sign can be corrected. Use binary elimination to track both the XOR and its correction. Install these combinations with CX, then measure in reverse order so every correction retains its controls. Reject stalled searches. The 120-trial limit and early stopping make this a heuristic.

## Evidence

All ten targeted loaders improved. The other five retained their exp-228 binaries. Symbolic checks cover all 1219 valid addresses, arbitrary 35-bit target words and measurement signs. Alternate probes passed. The official local chemistry verifier passed 78016 shots.

| Metric | exp-228 | exp-229 |
|---|---:|---:|
| CCX per pass | 3458 | 3415 |
| Qubits | 405 | 405 |
| Reaction depth | 1556 | 1310 |
| Operations | 698913 | 716165 |
| Chemistry cost | 253143869.15 | 251511662.47 |
| Local portfolio GM | 33.47698785 | 33.54924903 |

The 18-member archive reuses the [Kaliden inverse](../exp-225/README.md) upstream report and exp-182 M15 DQI report by hash. Only chemistry was freshly verified.

## Replay

Restore [inputs](../../module/public-portfolio.md) through exp-228, including its generated files and the pinned exp-225 kernel output. Use the project interpreter with assertions enabled.

```powershell
python -B experiments/exp-229/build.py
python -B data/verifiers/dfthcsos/verify.py experiments/exp-229/out/dfthcsos > experiments/exp-229/verifier.log
python -B experiments/exp-229/assemble.py
python -B src/tools/portfolio_receipt.py experiments/exp-229/receipt.json
```
