# Exp-264 — Residue-preserving Chemistry dictionary pruning

Screened seven smaller fixed-vector dictionaries before attempting weight fitting or loader compilation. Source: the exp-258 Chemistry NPZ, SHA-256 `06e259ba9cfda30b26905149977e8ab8e0bf294247a00de488081d7c73e69e30`.

Greedy leaf removal minimizes incremental unrestricted tensor-span projection error, subject to the original group and address-residue capacities. The mapping preserves `(76 + source_leaf_id) % 16 == new_row_address % 16`; some slots repeat a retained vector. This preserves low-four-address-bit relations, without asserting that every compiler relation or an implemented loader is preserved.

Each deletion updates the projection in a reduced orthonormal basis. An independent QR projection of each final selected dictionary checks the accumulated error. The source dictionary has condition number 384.08 and unrestricted span floor 0.01238065 Ha.

| Vectors per group | Unique leaves | Duplicate slots | Unrestricted error floor, Ha |
| ---: | ---: | ---: | ---: |
| 126 | 1126 | 8 | 0.0262917430 |
| 123 | 1103 | 4 | 0.0345177524 |
| 119 | 1071 | 0 | 0.0406354286 |
| 111 | 999 | 0 | 0.0526146343 |
| 103 | 927 | 0 | 0.0683500905 |
| 95 | 855 | 0 | 0.0804963015 |
| 63 | 567 | 0 | 0.2799445446 |

Every selected dictionary exceeds the necessary 0.020 Ha gate even after relaxing grouped PSD/rank constraints. No weight refit, loader circuit or submission was produced. These numerical lower bounds apply to the selected fixed-vector dictionaries, not every possible selection at a given size. Greedy selection and the group ordering are not globally optimized.

The [record](../../evals/2026-12-21-exp264/summary.json) retains deletion histories and independently recomputed floors. Temporary `b*.npz` files contain mapping/word tables only: they are not valid submission files. Reported heuristic resource counts are conditional estimates, without an implemented loader.

```powershell
$env:OPENBLAS_NUM_THREADS='2'
.\.venv\Scripts\python.exe tmp/github_publish/experiments/exp-264/test_prune.py
.\.venv\Scripts\python.exe -u tmp/github_publish/experiments/exp-264/prune.py tmp/exp258/submission.zip tmp/competition_data_refresh/verifiers/dfthcsos fresh_output
```

Tests compare 60 single-deletion gains with direct projections, exercise ten sequential selections, and check residue alignment and duplicate mapping.
