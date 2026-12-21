# Exp-245 — Warm continuation of the 22×63×19 Chemistry fit

Exp-236 ended at its 100-iteration limit with error still decreasing. This experiment warm-starts from its saved continuous vectors and weights for up to 1,000 further L-BFGS-B iterations. The optimizer history is reset; this is continuation from the physical parameters, not restoration of L-BFGS history. No retained submission component is changed.

```text
python ../exp-236/test_gradient.py
python ../exp-236/train.py submission.zip verifiers/dfthcsos exp228_cover.npz output 1000 exp236_output
```

Use exp-208, exp-228's coverage initialization, exp-236's terminal output directory and two OpenBLAS threads. Optional warm-start support in the shared trainer checks parameter shapes and independently reconstructs the starting two-body residual against the source summary. It records the source NPZ SHA-256 and refuses to use the same source/output directory. Checkpoints save normalized physical vectors, weights, one-body rows and the best expanded-objective error, allowing a stopped run to supply a later warm start. The existing analytic-gradient tests pass. The source checkpoint's 195.856742131 mHa error is reproduced at startup.

The [progress record](../../evals/2026-12-20-exp245/progress.json) is a checkpoint snapshot while the job runs; absent `final_error` means the run is not finished. Reported iteration numbers count this new optimizer run only. The best NPZ and live log remain outside Git, under `tmp/exp245` and `tmp/exp245.log` in the workspace.

A read-only independent review confirms the existing evidence does not exclude this shape: rank cap 418 exceeds the necessary spectral rank 290, and the selected coverage span floor is 17.997 mHa. These necessary conditions do not establish feasibility under group/rank constraints. The fixed-vector grouped fit had error 644.417 mHa; exp-236's joint fit reached 195.857 mHa in 100 iterations and had not converged.

This remains a two-body feasibility probe. The gate is 20 mHa. One-body reconstruction, identity offsets, effective normalization, angle quantization and loader synthesis are not optimized by this objective. Previous rounding increased exp-236's error to 357.525 mHa; exp-237 likewise lost continuous feasibility after rounding. At the incumbent normalization and 3,220 loader Toffolis, this shape's conditional aggregate projection is only 35.82847. Exceeding the recorded leader's 36.97325 would require at most 2,718 loader Toffolis per pass at that same normalization. Those figures are conditional resource budgets from exp-227, not achievable or submitted scores for this fit.

After termination, compare the direct reconstructed residual with the official vector evaluator before interpreting continuous accuracy. Any future submission also needs every remaining accuracy, quantization, synthesis and cost gate verified. The Top 1 objective remains unmet.

A possible subsequent conditioning comparison is suggested by the [source row-weight norms](../../evals/2026-12-20-exp245/source_stats.json), which range from 0.02765 to 0.53748. With raw vector row `v = r*u`, normalization preserves the physical vector and scales its raw-coordinate gradient by `1/r`. A bounded future A/B could compare unit radii with clipped row-weight-proportional radii, using one frozen completed checkpoint, identical weight scale and fresh optimizer history in both arms. This is an initialization change, not permission to rescale a running L-BFGS history. It has not been tested on this full Chemistry fit and does not address angle quantization or cost.
