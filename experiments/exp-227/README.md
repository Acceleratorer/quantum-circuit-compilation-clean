---
id: exp-227
title: Share low products with the output and measure encoded scratch
task: dfthcsos
status: verified_local
date: 2026-12-23
---

The first switch that computes each low product now also updates its output bits. The final output group shares the high-wire encoding. The compiler measures the remaining scratch in the source order and solves each conditional sign with Z and CZ on surviving wires. This removes the separate final batch from exp-226.

Keeping the last eight high scratch wires unencoded failed quadratic phase repair on all four loaders. Fifteen worked at 3468 CCX per pass. Ten worked at 3459 CCX, without a claim of optimality.

| Loader | exp-226 | exp-227 |
|---|---:|---:|
| 1 | 257 | 251 |
| 5 | 254 | 251 |
| 7 | 254 | 251 |
| 11 | 253 | 250 |

All 15 loaders passed symbolic word and phase checks on 1219 addresses plus alternate probes. The local official chemistry verifier passed 78016 shots at 405 qubits. Cost fell from 253751201.87 to 253181827.44. Reaction depth rose from 1371 to 1558 and operation count rose from 693993 to 700905.

The archive retains the [exp-226 sources](../exp-226/README.md), including the upstream Kaliden inverse receipt and exp-182 M15 DQI receipt. All 18 hashes passed. Local GM rose from 33.45025838 to 33.47531476. No Kaggle submission.

## Reproduce

Restore exp-226 inputs and run from the repository root with project Python and assertions enabled.

```powershell
python -B experiments/exp-227/build.py
python -B data/verifiers/dfthcsos/verify.py experiments/exp-227/out/dfthcsos > experiments/exp-227/verifier.log
python -B experiments/exp-227/assemble.py
python -B src/tools/portfolio_receipt.py experiments/exp-227/receipt.json
```
