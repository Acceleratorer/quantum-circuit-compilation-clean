# Exp-251 — Chemistry leaf ordering

Tested twelve deterministic within-group leaf orders without changing Chemistry's shape or represented tensor. Each permutation moves `U`, `W` and the corresponding angle-word rows together. The first 76 one-body rows and every other parameter remain fixed.

The candidates are identity, reversal, cyclic shifts 1/16/64, lexicographic angle orders starting at columns 0/5/25/50, greedy bitwise-Hamming paths starting at the first or lightest leaf, and a random control seeded 251. All twelve are compiled at slots 0, 7 and 14; the best two proxy totals receive complete 15-slot compilation. A proxy is a selection heuristic, not a guarantee about the uncompiled slots.

| Order | Three-slot proxy | Full loader Toffolis | Calculated Chemistry cost |
| --- | ---: | ---: | ---: |
| Retained archive | — | 3,220 | 244,110,047.13227 |
| Identity, rebuilt | 762 | 3,612 | 258,989,714.13209 |
| Cyclic shift 64 | 831 | 4,059 | 275,957,089.51199 |

All eleven changed orders have worse proxy totals than identity (831–840 versus 762). The selected changed order also loses on the complete family. No candidate is submitted. Other changed orders have only three compiled slots; this experiment does not prove their complete cost or rule out every possible permutation/compiler combination.

The two complete families pass the official word-level accuracy check. Recomputed physical metrics agree within the asserted tolerances; the shifted error is 0.019999999958000034 Ha and lambda_eff is unchanged at 46.86214096693458. All 60 unique compiled loaders pass exact replay on legal forward/reverse inputs, including phase and scratch checks, fit the 128-qubit cap, and agree with Kickmix's Toffoli count. The complete losing families do not receive redundant full native verification. Costs here are calculated resource costs, not Kaggle scores.

The compiler is the existing unmodified ThemBones implementation with seven-bit words, J=5, low_bits=4, seed=0 and effort=1; its hash and slot results are in the [evaluation](../../evals/2026-12-21-exp251/summary.json). The retained archive, rather than the more expensive identity rebuild, is the acceptance baseline. Independent tests cover all twelve permutation generators, weighted tensor invariance, exact inverse mappings, unchanged fixed fields and rejection of duplicate leaf indices.

From the task workspace with existing local dependencies:

```powershell
$env:OPENBLAS_NUM_THREADS='2'
.\.venv\Scripts\python.exe tmp/github_publish/experiments/exp-251/test_reorder.py
.\.venv\Scripts\python.exe -u tmp/github_publish/experiments/exp-251/reorder.py tmp/exp240_alex/submission.zip tmp/competition_data_refresh/verifiers/dfthcsos tmp/exp210_kit/python/bltc tmp/exp251
```

Use a fresh output directory. Binary/NPZ artifacts stay in ignored workspace storage. Deterministic permutation hashes keep the tracked evaluation small.
