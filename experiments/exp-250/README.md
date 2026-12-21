# Exp-250 — Zero-weight Chemistry padding

Tested whether padding every Chemistry group from 127 to 128 leaves improves compiled addressing. The retained shape is 9 groups, 127 leaves, 45 columns. Adding one zero-weight leaf per group preserves the represented tensor; the new address table has 1,228 rows instead of 1,219.

Three dummy vectors were tested: e0 (`zero`), the group's first vector (`first`), and its last vector (`last`). All original weights, vectors and angle words are retained. No other circuit family is opened or changed.

| Variant | Loader Toffoli total | Heuristic Toffoli | Qubits | Calculated Chemistry cost |
| --- | ---: | ---: | ---: | ---: |
| Retained | 3,220 | 6,422 | 405 | 244,110,047.13227 |
| zero | 4,075 | 6,837 | 407 | 285,845,423.01528 |
| first | 4,077 | 6,837 | 407 | 285,921,714.58077 |
| last | 4,083 | 6,837 | 407 | 286,150,589.27726 |

All variants preserve the official word-level physical metrics within the asserted tolerance and pass its accuracy check. Each of the 45 compiled loaders passes exact forward/reverse replay, including phase and scratch, and agrees with Kickmix's Toffoli count. All loader circuits fit within 128 qubits. Compilation uses the existing ThemBones implementation, 7-bit angles, J=5, low_bits=4, seed=0, effort=1; the compiler hash is in the [record](../../evals/2026-12-21-exp250/summary.json).

Padding makes cost at least 17.10% worse for these compiler settings. No full native Chemistry run or Kaggle submission was made for these losing candidates. These calculated costs are not Kaggle scores. This rejects these three concrete variants, not every possible padded compiler.

Run from the task workspace with the existing local dependencies:

```powershell
.\.venv\Scripts\python.exe tmp/github_publish/experiments/exp-250/test_pad.py
$env:OPENBLAS_NUM_THREADS='2'
.\.venv\Scripts\python.exe -u tmp/github_publish/experiments/exp-250/pad.py tmp/exp240_alex/submission.zip tmp/competition_data_refresh/verifiers/dfthcsos tmp/exp210_kit/python/bltc tmp/exp250
```

The output path must be new. The independent small tensor test covers nine padding cases. Binary families stay in ignored workspace storage; source and small evaluation records are tracked.
