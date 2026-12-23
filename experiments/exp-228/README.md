# Exp-228 • Fit 22*63*19 with inherited chemistry leaves

The fitter now accepts an optional shape argument and saves its column count; defaults remain 22×63×19. The audit and shared trainer keep a 19-column fallback for older NPZs. [Exp-248](../exp-248/README.md) documents and checks the 18×63×23 use and legacy initialization compatibility.

Run with NumPy, SciPy, Kickmix and the official verifier data available.

```
python regroup.py submission.zip verifiers/dfthcsos overlap.npz
python audit.py submission.zip verifiers/dfthcsos overlap.npz
python regroup.py submission.zip verifiers/dfthcsos coverage.npz coverage
python audit.py submission.zip verifiers/dfthcsos coverage.npz
```

Use exp-208 and two OpenBLAS threads to reproduce the recorded runs. The factorization archives remain outside Git. Each run saves its selected leaf indices, group covariance matrices, orthonormal group bases and a JSON progress record. The audit saves a separate JSON file.

This initialization reuses the parent's decoded leaf vectors. Within each of the nine original groups, coefficient columns are clustered by absolute overlap. Four groups receive three subgroups and five receive two, giving 22 groups in total. Each subgroup selects 63 rows with the largest weight on its cluster. The coverage variant excludes the first subgroup's leaves from the second subgroup. It reuses 1,135 distinct leaves, compared with 887 for the overlap variant.

Each group is projected into an orthonormal basis of its selected leaf dyads. Holding other groups fixed, the squared two-body residual is minimized by the positive part of the leading 19 eigenvectors of the local residual. Run 100 cyclic sweeps. Error is evaluated directly in the shared orthonormal basis plus its fixed outside residual, avoiding cancellation in a norm expansion.

The overlap run reaches 0.785099 Ha two-body error and the coverage run 0.644417 Ha. The gate is 0.020 Ha. The official word evaluator independently checks recovered W coefficients and the repeated angle rows. Identity offsets are zero in this audit. The large one-body errors and lambda values are therefore not optimized candidate results.

The audit also reports the projection residual outside the span of all selected dyads, even allowing arbitrary coefficients across groups. This is a lower bound for these selected vectors. The overlap variant's 0.130410 Ha span floor alone excludes it at the accuracy gate. The coverage floor is 0.017997 Ha, which permits but does not prove the possibility of passing. Its restricted group factorization remains far above that floor.

These runs assess two inherited-leaf initializations. They do not rule out a different fit of 22*63*19, jointly trained leaf vectors, other assignments or better local optima. Neither configuration produced loaders or a candidate submission. See [training records and official audits](../../evals/2026-12-20-exp228/summary.json).
