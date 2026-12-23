# Exp-243 — Finite three-column Chemistry rotations

Exp-242 found no improving pairwise rotation. Here sample 100 triples per group with replacement, and try two independent random orthogonal initial rotations of each triple. Follow each finite perturbation by at most 30 exact pairwise endpoint-descent steps within that triple. This permits temporary increases relative to the incumbent before checking the final result. Accept only an improvement greater than 1e-11 in the three-column contribution to the official two-body norm.

```text
python test_triples.py
python triples.py candidate.zip verifiers/dfthcsos output 100
```

The input is exp-240's verified archive. Seed is 243 and the recorded run uses two OpenBLAS threads. The augmented row is the NPZ's stored `H2_I`, as established in exp-242 and checked here against `verify.native_inputs` and official `lambda_h2`. Orthogonal rotations preserve all row inner products, including native-offset inner products, so the Hamiltonian residuals and energy gap remain fixed in exact arithmetic. Every random restart and final group covariance are checked numerically.

The runnable small check confirms beneficial updates on seeded random matrices, attempt counts, covariance preservation, monotonic acceptance and an all-zero input. The full run tests **1,800 starts** across 900 triple selections, covering **895 distinct group/triple combinations**. None passes the acceptance threshold. The most negative local delta is only about -5.33e-15, consistent with floating-point roundoff. Every parameter array remains exactly identical. Official input metrics are checked once and reused for the identical result: lambda_eff 46.86214096693458, both errors below 0.020 Ha, no score improvement.

The [evaluation record](../../evals/2026-12-20-exp243/summary.json) contains per-group counts, deltas, covariance-search settings and official metrics. This bounded random search does not establish a global optimum or exclude untested triples, larger simultaneous rotations or different factorizations. No new loaders or submission archive are produced. Candidate NPZ remains outside Git.
