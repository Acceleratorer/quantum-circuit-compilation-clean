# Exp-256 — Chemistry batch-size tradeoff

Changed the loader batch size from five to six, seven or eight seven-bit angle words, retaining every physical parameter and the exact original angle table. Fewer loaders might amortize address-cache cost, but additional persistent word qubits and changed synthesis structure can offset that saving.

| Batch J | Low address bits | Complete loader Toffolis | Total scoring qubits | Calculated Chemistry cost |
| --- | --- | ---: | ---: | ---: |
| Retained 5 | — | 3,220 | 405 | 244,110,047.13227 |
| 6 | 4 | 4,159 | 412 | 284,588,158.63528 |
| 7 | 4 | cache rejected | — | — |
| 8 | 4 | cache rejected | — | — |
| 6 | 5 | 6,217 | 412 | 364,056,602.38988 |
| 7 | 5 | 5,972 | 419 | 360,620,763.93846 |
| 8 | 5 | 6,084 | 426 | 371,117,227.44508 |

Four complete families (47 unique loaders) pass exact forward/reverse replay including phase and scratch. Kickmix's Toffoli count agrees with each compiler result. Physical words, tensor factors, offsets and shifts remain byte-identical. The original word-level metrics pass accuracy; they are shared by all these exact-table families. Static resource prices are independently checked with the official `resource_costs` and `score_from_metrics` functions, using actual circuit register layouts. This is not full native verification or a Kaggle score.

The four-low-bit compiler configurations need 69 high monomials but have only 68 slots at J=7 and 61 at J=8. These are capacity rejections of those compiler configurations, not impossibility results for the batch sizes. The official verifier independently enforces a 128-qubit cap per ANGLE circuit (`verify.QUBIT_CAP` and `rejection_reason`), so simply lifting the compiler's cap is not valid.

The existing ThemBones source is loaded into fresh module instances with in-memory constants `BROT=7` and `J` set for each experiment. Source code and upstream files are not modified. Analysis, compilation and register emission all use that constant; exact replay and official layout/resource checks validate the changed geometry. Seed=0 and effort=1 are used. The source SHA, capacities, per-slot results and resources are in the [record](../../evals/2026-12-21-exp256/summary.json). The source attribution is the existing ThemBones public compiler through BLTC, Apache-2.0, as in exp-244.

None beats the retained family; no full native run or submission is justified. Binaries and the repeated NPZ files remain ignored outside the publishing repository.

```powershell
$env:OPENBLAS_NUM_THREADS='2'
.\.venv\Scripts\python.exe -u tmp/github_publish/experiments/exp-256/batches.py tmp/exp249/submission.zip tmp/competition_data_refresh/verifiers/dfthcsos tmp/exp210_kit/python/bltc fresh_output
```
