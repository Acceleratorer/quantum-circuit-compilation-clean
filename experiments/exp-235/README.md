# Exp-235 • Audit Dennis's completed coefficient refit

The public [Circuit Cost and Coefficient Audit](https://www.kaggle.com/code/dennis6886/qcc-circuit-cost-and-coefficient-audit) completed during this experiment. Its output was downloaded with Kaggle CLI, retaining the accompanying LICENSE and NOTICE outside Git. No notebook source was executed.

Run `python audit.py parent/submission.zip downloaded/submission.zip verifiers/dfthcsos` with exp-208 and the official data. Each member is streamed through ZIP CRC validation and hashed. All 18 member names match and only `dfthcsos/submission.npz` differs. Both the angle words and tree edges match the parent exactly, so the existing loader verification and resource counts apply. The official word evaluator checks the new coefficients and accuracy gates.

The refit's cost is 244110052.7071347, compared with the retained chemistry cost 244110051.09578738. Its projected aggregate score is 33.648759926. It improves its own upstream table by about 0.004 cost units according to the downloaded log, but remains above our retained cost. No components were replaced or submitted.

The [audit record](../../evals/2026-12-20-exp235/summary.json) includes archive and changed-member SHA-256 values, changed arrays, official metrics and the comparison. These calculations reuse the existing resource counts because the other 17 files and the declared words are unchanged. A full portfolio run was not repeated.
