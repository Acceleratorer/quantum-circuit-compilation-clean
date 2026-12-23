# Exp-237 • Train the 44-column chemistry fit and refit after rounding

Use exp-208, the exp-216 weights and two OpenBLAS threads.

```
python test_angles.py submission.zip verifiers/dfthcsos
python train44.py submission.zip verifiers/dfthcsos exp216.npz output 100
python ../exp-236/audit.py submission.zip verifiers/dfthcsos output
python refit.py submission.zip verifiers/dfthcsos output/quantized.npz refit.npz
python audit_refit.py submission.zip verifiers/dfthcsos output/quantized.npz refit.npz refit_audit.json
```

The shared exp-236 optimizer now accepts a fixed-group weight file as well as the earlier regrouped covariance initialization. The 9*127*44 fit starts with two-body error 20.545881 mHa. It jointly changes 137,160 raw vector and weight parameters, using the same analytic gradients checked in exp-236. After 100 iterations its direct error is 17.659105 mHa. The official continuous-vector evaluator confirms that error. One-body reconstruction, offsets and cost are outside this training objective.

The angle inversion now chooses between the two signs of each reverse Givens merge to stay close to the parent's angle chart. Zero-amplitude branches retain the reference angle. Global row signs are allowed because the Hamiltonian uses the row dyads. Tests preserve the original grid words exactly on 256 independent eight-orbital examples and all 91,425 real parent entries. Continuous trained rows reconstruct up to their row sign within 1e-12.

Rounding the new vectors to the seven-bit grid changes 31,846 angle entries, including 29,602 whose parent amplitude was nonzero in the original table. The official two-body error becomes 47.988547 mHa. Refitting just the weights for 600 block-coordinate sweeps reduces it to 44.378750 mHa. The final word evaluator independently confirms this value, which exceeds the 20 mHa gate.

The results show that this continuous 44-column initialization can cross the two-body tolerance before rounding. They provide no valid 44-column submission. The discrete table, one-body accuracy, normalization cost and loaders still require work. The rounded table's mixed-rank sum is 517 and its joint rank 514, compared with 385 for both on the parent table. These are synthesis diagnostics rather than circuit costs. Telescoping prevents column reordering alone from reducing this new rank sum below 514.

See the [continuous training record](../../evals/2026-12-20-exp237/summary.json), [rounding audit](../../evals/2026-12-20-exp237/audit.json), [refit trajectory](../../evals/2026-12-20-exp237/refit.json) and [final word audit](../../evals/2026-12-20-exp237/refit_audit.json). No archive or submission was produced.
