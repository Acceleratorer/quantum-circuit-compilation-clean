# Exp-273: Grouped dual screen on the selected exp-270 dictionary

The bounded numerical dual screen gives a direct-validated necessary floor of
**20.0006338642461 mHa**, exceeding the20 mHa gate by0.0006338642461 mHa.
This numerically excludes the selected exp-270 fixed dictionary even with
unlimited grouped rank and no PSD restriction. It is a floating-point
witness, not a formal rational certificate or an exclusion of all B126
dictionaries.

This experiment is a small wrapper around exp-272's shared setup and bounded
PCG implementation; no second algorithm is copied. It opens only the
exp-270 mapping, pinned to SHA-256
`175726ca19c1ab6032a5572eb8ae543418127fac4608cb66ad43d3d503293c79`.
The parent Chemistry NPZ remains pinned to
`06e259ba9cfda30b26905149977e8ab8e0bf294247a00de488081d7c73e69e30`.
The dictionary contains1,129 unique source leaves, grouped by
`source_leaf_id//127`; duplicate slots add no span.

The unrestricted span floor is17.4821679251464 mHa. PCG stopped after50
iterations when its witness crossed the gate, and the witness was then
reconstructed and validated directly. Iteration time was11.31 seconds;
setup15.36 seconds; total27.56 seconds. The run stayed below the
300-iteration/60-second bound. The true relative residual remained1.64;
convergence is not needed for a valid finite dual witness.

| Direct numerical check | Result |
|---|---:|
| `<A,D>` | 9.439915960853906e-5 |
| `||D||²` | 9.43991596084647e-5 |
| Maximum within-group entry of `R.T D R` | 9.15e-20 |
| Maximum `R.T D R - M` residual | 1.22e-19 |
| Maximum `R.T Y - I` residual | 1.20e-15 |

Direct inner products and norms agree with the coefficient formulas. The
small threshold margin is reported explicitly; no formal error enclosure
is claimed. No weight fitting, optimization, compilation or native circuit
evaluation runs.

`tmp/exp273/summary.json` records provenance, all ten-iteration checks,
the validated bound and numerical residuals. `tmp/exp273/witness.npz`
preserves M and the selected source leaf IDs.

```
$env:OPENBLAS_NUM_THREADS='2'
.venv/Scripts/python.exe tmp/github_publish/experiments/exp-272/test_pcg.py
.venv/Scripts/python.exe -u tmp/github_publish/experiments/exp-273/screen.py
```

The runner requires a fresh output summary. Shared tests passed on twenty
small systems, where the converged dual equals direct finite grouped
least-squares projection and satisfies dual orthogonality. The wrapper also
passed Python compilation checking.
