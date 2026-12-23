---
id: exp-226
title: Encode initial chemistry outputs on live high wires
task: dfthcsos
status: verified_local
date: 2026-12-23
---

The first output group needs no clean temporary wires. Treat its high controls as linear forms at the initial snapshot and solve their low coefficients jointly with the next group. This skips eviction and reconstruction of three products. Final cleanup stays unchanged. This corrects the first-group assumption in exp-208.

| Loader | exp-207 CCX | New CCX |
|---|---:|---:|
| 1 | 260 | 257 |
| 5 | 259 | 254 |
| 7 | 260 | 254 |
| 11 | 259 | 253 |

The other eleven loaders are unchanged. Each pass uses 3474 CCX, down from 3494. The symbolic check covers 1219 addresses, arbitrary 35-bit words and measurement signs for each loader. All alternate probes passed. The official local verifier passed 78016 shots at Q405 with cost 253751201.86877.

The 18-member archive projects to 33.45025838 with the [Kaliden inverse](https://www.kaggle.com/code/kalidenaiarys/vqcc-33-88501-529-phase-blocks-to-529-cz-gates) and Maoxin123 M15. The inverse receipt comes from the upstream kernel and DQI from exp-182. Both match the archive by hash. Only chemistry was freshly verified. The reference leaderboard target is historical. No submission.

## Reproduce

Restore [inputs](../../module/public-portfolio.md) through exp-207 and the exp-225 kernel output in tmp/latest_candidates/kaliden. From the root run with the project Python.

```powershell
python -B experiments/exp-226/build.py
python -B data/verifiers/dfthcsos/verify.py experiments/exp-226/out/dfthcsos > experiments/exp-226/verifier.log
python -B experiments/exp-226/assemble.py
python -B src/tools/portfolio_receipt.py experiments/exp-226/receipt.json
```

## Prior submissions

Run audit.py with the exp-219, exp-221 and exp-225 downloads. [All 15 loader hashes](../../evals/exp-226-xor-audit.json) match exp-175 for each. [Exp-193](../exp-193/README.md) gives counterexamples for loaders 1–14 under SCORING_README lines 240–245. Treat those scores as benchmarks pending clarification. The chemistry NPZ differs between exp-219 and exp-221.
