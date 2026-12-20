# Exp-241 — Direct factor refinement with fixed Chemistry words

This tests whether the exp-216 44-column weights can cross the two-body accuracy gate using a different optimizer while retaining all exp-208 words, tree edges and loaders.

```text
python test_fixed.py
python fixed.py submission.zip verifiers/dfthcsos exp216.npz output 300
python ../exp-238/audit.py submission.zip verifiers/dfthcsos output/best.npz output/best.npz output/audit.json
```

The recorded run uses two OpenBLAS threads. `prepare` from exp-210 supplies orthonormal block coordinates and their Gram operator. Optimize the rank-44 factors directly with L-BFGS-B. Evaluate the squared residual as an expansion around the starting covariance, retaining the directly computed starting residual. This avoids subtracting large nearly equal full target norms at every objective evaluation. The gradient follows from the same quadratic covariance operator. The final residual is independently reconstructed by exp-210's residual function before saving weights.

The small check compares three anchored objectives and all 72 factor derivatives against direct dense reconstruction and finite differences. It passed. After 300 iterations and 312 objective calls, error decreases from **20.545881147 mHa** to **20.545804710 mHa**. Anchored and directly reconstructed errors agree. The optimizer reaches its configured iteration limit; this is a bounded experiment rather than a convergence or optimality claim.

The reused exp-238 official word audit independently checks the two-body error and unchanged table structure. Identity offsets are set to zero with the new shape solely for this two-body check; one-body accuracy and normalization cost are not optimized or established. The two-body error still exceeds the **20 mHa** gate, so no new loader or submission archive is produced. The saved weights remain outside Git.

See [optimizer measurements](../../evals/2026-12-20-exp241/summary.json) and [official word audit](../../evals/2026-12-20-exp241/audit.json). The tiny improvement provides no evidence that this fixed-table refinement can close the remaining accuracy gap.
