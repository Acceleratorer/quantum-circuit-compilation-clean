# Exp-217 • Change the decoded leaves of the 44-column fit

From this directory run these commands with one OpenBLAS thread. Use the exp-208 archive, official verifier directory and the weights saved by exp-216.

```
python test_scan.py
python scan.py submission.zip verifiers/dfthcsos exp216.npz edits.npz
python refit.py submission.zip verifiers/dfthcsos edits.npz refit.npz
```

The screen holds weights fixed. Each leaf edit or exchange updates the factor X by an outer product. Expand the corresponding squared residual change and bound the remaining quadratic form by the residual Frobenius norm. The best swap and best angle were also evaluated by rebuilding the matrix. Row indices start at zero after excluding the first 76 one-body rows.

None of the 580,644 cross-group exchanges improved error. Among 166,874 nontrivial one-step angle changes, 6,745 individually reduced squared error by more than 1e-15. Combining all of them increased error to 20.869 mHa. Limiting edits to the best per row changed 1,087 entries and reached 20.541 mHa. After 600 additional projection sweeps the error reached 20.528 mHa, still above 20 mHa.

This is a numerical experiment. The edited table requires new loaders and has not passed the accuracy gate. No submission was produced. See the [screen and refit measurements](../../evals/2026-12-20-exp217/summary.json).
