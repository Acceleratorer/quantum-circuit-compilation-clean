# Exp-236 • Jointly train continuous chemistry vectors and weights

Run with two OpenBLAS threads and exp-208 plus the coverage initialization from exp-228.

```
python test_gradient.py
python train.py submission.zip verifiers/dfthcsos exp228_cover.npz output 100
python audit.py submission.zip verifiers/dfthcsos output
```

The trainer now also accepts an optional final warm-start directory argument. [Exp-245](../exp-245/README.md) documents that continuation and its provenance/residual checks. Omitting it preserves this experiment's initialization and optimizer settings. Checkpoint summaries now additionally include the best expanded-objective error.

Unlike the fixed-vector projection experiments, this fit changes every vector and weight. Normalize each raw vector to the unit sphere, form the weighted lower-triangle dyads and minimize one quarter of the squared two-body Frobenius residual. The 22*63*19 model has 131,670 parameters. Weights are scaled by their starting RMS, 0.0401396330, to keep their parameterization comparable to the unit vectors. L-BFGS-B uses 15 history pairs, up to 40 line-search steps, ftol 1e-14 and gtol 1e-8.

The model uses analytic gradients through the dyad construction and vector normalization. All 432 parameter derivatives on 12 independent four-orbital examples agree with centered finite differences. The expanded norm objective agrees with direct matrix reconstruction. The final full-size residual is also checked directly, then compared with the official vector evaluator.

The [training record](../../evals/2026-12-20-exp236/summary.json) reports a decrease from 0.644416603 Ha to 0.195856742 Ha in 100 iterations and 104 objective evaluations. The iteration limit was reached. This does not establish a local optimum. One-body error, normalization cost and identity offsets were outside this feasibility objective.

For the [official audit](../../evals/2026-12-20-exp236/audit.json), invert the ordered Givens tree to recover angles for every trained row. All 1,386 continuous rows reconstruct within 1e-12 before rounding. Round to multiples of pi/64 and reconstruct again. The official two-body errors are 0.195856742 Ha continuously and 0.357524970 Ha after rounding. Both exceed 0.020 Ha. Audited one-body errors remain large because the old one-body vectors and zero identity offsets have not been refitted.

The audit saves the rounded angle table outside Git. It has no new loaders, and neither continuous nor quantized result is a valid submission. Next stages would need to address the accuracy gate, rounding, one-body reconstruction, cost and loader synthesis jointly. No change was made to the retained portfolio.
