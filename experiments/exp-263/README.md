# Exp-263 — Exact Chemistry column split and resource gate

Partitioned each original 45-column group into two or three groups, duplicating its 127 vectors and words. The new shapes are **18×127×23** (with one zero-padded column per original group) and **27×127×15**. This preserves the real-arithmetic two-body tensor, one-body shift, and normalization; it does not require training or angle rounding.

Both complete word tables pass the unchanged official word-level accuracy check, with physical metrics agreeing with the parent within the asserted tolerances. However, the resource model rejects the proposed oracle-reuse route before a circuit is built:

| Shape | Selection bits | Heuristic Toffolis | Total qubits | Cost if parent 3,220-Toffoli oracle were reused free |
| --- | ---: | ---: | ---: | ---: |
| Parent 9×127×45 | 11 | 6,422 | 405 | 244,109,870.41215 |
| 18×127×23 | 12 | 6,500 | 406 | 246,196,640.03872 |
| 27×127×15 | 12 | 6,422 | 406 | 244,712,610.83292 |

Thus even an ideal address wrapper with no added gates would be more expensive at the unchanged loader count. Lowering C alone does not lower the measured total qubits for these partitions. A new loader would need at most **3,165** or **3,204** Toffolis per pass respectively just to beat the parent, before accounting for any wrapper overhead. Independent synthesis of a cheaper loader remains open; this is not an impossibility result for the shapes.

No address-remapping circuit, ANGLE family, full native receipt or submission is produced. The displayed costs are explicitly conditional estimates from the official heuristic model and unchanged normalization, not costs of implemented new circuits or Kaggle scores.

The [record](../../evals/2026-12-21-exp263/summary.json) binds the exact parent NPZ and contains every official metric and price. Independent small tests check four column partitions, zero padding, the full reconstructed two-body tensor, offset shift, normalization and unchanged one-body prefix. Only the Chemistry NPZ is opened from the exp-258 archive.

```powershell
$env:OPENBLAS_NUM_THREADS='2'
.\.venv\Scripts\python.exe tmp/github_publish/experiments/exp-263/test_split.py
.\.venv\Scripts\python.exe -u tmp/github_publish/experiments/exp-263/split.py tmp/exp258/submission.zip tmp/competition_data_refresh/verifiers/dfthcsos fresh_output
```
