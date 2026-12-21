# Exp-246 — Controlled comparison of raw-vector radius initialization

Completed follow-up to exp-245. Do not start from a live training directory: the source must contain a terminal `final_error`, and the source NPZ must remain unchanged for both arms. The experiment starts two fresh L-BFGS-B runs from the same physical vectors and weights, with identical weight scale, options and maximum iteration budget.

```text
python test_radii.py
python compare.py submission.zip verifiers/dfthcsos exp228_cover.npz exp245_output output 100
```

The unit arm initializes every raw vector at radius one. The row-scaled arm sets `r = clip(norm(W_row)/median_positive_norm, 0.5, 2)` and divides all radii by their RMS. The model normalizes each raw row internally, so these radii change optimization coordinates without changing the initial physical factorization. For raw row `v = r*u`, the raw gradient is the unit-row gradient divided by `r`; the initial physical gradient step therefore scales by `1/r**2`. Row-weight norm is a sensitivity proxy, not an exact curvature or cost model.

The source checkpoint SHA-256 is recorded and rechecked after both arms. Each arm records the initial direct residual, evaluations, checkpoints, final direct residual, stop reason, wall time and final raw-radius range. The final direct residual is compared with the expanded objective. Saved NPZs contain normalized physical rows, so a later restart deliberately resets the radius initialization and L-BFGS history. The current exp-245 run is not modified or rescaled.

`test_radii.py` passed 12 independent physical/objective/gradient-invariance examples, all 432 centered finite differences and the zero-row-weight edge case.

The [full-data comparison](../../evals/2026-12-20-exp246/summary.json) starts at 72.819275881 mHa and completes 100 iterations and 102 objective evaluations in each arm. Unit radii reach **71.512011261 mHa**; row-scaled radii reach **70.768340911 mHa**, a final residual ratio of 0.989600763. The source hash remains unchanged. Recorded wall times are 37.54 and 97.82 seconds respectively, so these results establish a modest residual improvement at matched objective counts, not a wall-time improvement. Both runs hit their iteration limit.

Exp-236's official vector/quantization audit independently matches both continuous errors. Seven-bit rounding gives **325.249128614 mHa** for the [unit arm](../../evals/2026-12-20-exp246/unit_audit.json) and **323.116460383 mHa** for the [row-scaled arm](../../evals/2026-12-20-exp246/row_scaled_audit.json). Both exceed the 20 mHa gate, as do the continuous fits. Audited one-body errors and effective normalization remain unoptimized. This confirms that a modest conditioning gain alone does not solve the discrete representation or score problem. No loaders or candidate submission were produced.
