# Exp-272: Bounded grouped dual excludes the selected exp-268 dictionary

A finite numerical dual witness strengthens the necessary floor to
**20.2705433809 mHa**, exceeding the20 mHa gate. This excludes the selected
exp-268 fixed dictionary under the grouped unlimited-rank relaxation,
subject to floating-point numerical accuracy. It does not exclude every
B126 dictionary and is not a formal rational certificate.

The source NPZ and exp-268 mapping are pinned by SHA-256. Only their1,131
unique leaves are retained, with groups `source_leaf_id//127`. Setup
reconstructs the decoded symmetric-pair dictionary E, computes `E=QR`,
`A=Q.T target Q`, its orthogonal outside residual, and `Y=R^-T`.

For `H=Y.T Y` and `C=offgroup(Y.T A Y)`, PCG approximately solves
`offgroup(H M H)=C` on symmetric off-group M. The preconditioner applies
`Hgg^-1 residual_gh Hhh^-1` to each cross-group block. Every ten iterations
the actual residual and dual witness ratio are recomputed. Each finite M
already defines a valid witness; convergence is not required.

The run stopped at its first ten-iteration check after crossing the gate.
Iteration time was1.69 seconds and total time15.72 seconds, within the
300-iteration/60-second limit. The true relative residual was2.45, so no
converged dual optimum is claimed.

The retained witness `D=Y M Y.T` was reconstructed directly:

| Check | Result |
|---|---:|
| Direct `<A,D>` | 3.2975296155067906e-5 |
| Direct `||D||²` | 3.297529615506774e-5 |
| Maximum within-group entry of `R.T D R` | 1.24e-19 |
| Maximum `R.T D R - M` residual | 1.24e-19 |
| Maximum `R.T Y - I` residual | 9.22e-16 |

The direct norm and inner product agree with the independently evaluated
coefficient formulas. Adding their squared-ratio contribution to the
19.4401551641 mHa unrestricted span floor yields the reported bound. PSD
positivity and rank45 constraints remain relaxed, so the bound also applies
to feasible grouped rank45 factorizations on this same fixed dictionary.

`tmp/exp272/summary.json` contains monitor history, provenance and numerical
checks. `tmp/exp272/witness.npz` preserves M and selected source leaf IDs.
No factor fitting, compilation, other mapping or native circuit run occurs.

```
$env:OPENBLAS_NUM_THREADS='2'
.venv/Scripts/python.exe tmp/github_publish/experiments/exp-272/test_pcg.py
.venv/Scripts/python.exe -u tmp/github_publish/experiments/exp-272/pcg.py
```

The runner requires a fresh summary. Twenty seeded small systems compare
the converged dual with a direct finite grouped least-squares projection;
all agree within the stated test tolerances and satisfy dual orthogonality.
Exp-271's two simpler witnesses remain below the gate; this experiment
uses a stronger witness from the same dual space.
