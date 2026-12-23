# Exp-271: Chemistry grouped-span dual screen on the exp-268 dictionary

The two requested numerical grouped dual witnesses **do not cross20 mHa**.
This screen therefore does not rule out the selected dictionary under the
grouped unlimited-rank relaxation.

| Numerical necessary floor | mHa |
|---|---:|
| Unrestricted span | 19.4401551641 |
| Best individual cross-group pair | 19.4402892835 |
| Aggregate off-group witness | 19.4434597107 |

Only the1,131 retained unique leaves from exp-268 are used. Source-group IDs
are retained from `source_leaf_id//127`, so complete group permutation does
not change the block-diagonal constraint. The source NPZ and exp-268 mapping
are pinned to their exact SHA-256 hashes; no other dictionary is opened.

The decoded leaf outer products form E in the symmetric pair basis. With
`E=QR`, the code computes `A=Q.T target Q`, the orthogonal outside residual,
and `Y=R^-T`. For a cross-group pair, the symmetric witness
`D=(Y_i Y_j.T+Y_j Y_i.T)/2` is orthogonal to every allowed grouped tensor.
The necessary squared error is at least the outside squared residual plus
`<A,D>^2 / ||D||^2`. All cross-group pairs are screened. One additional
aggregate witness uses `M=offgroup(Y.T A Y)` and `D=Y M Y.T`.

The winning pair consists of source leaf605 in group4 and leaf117 in group0.
Its direct inner product is0.0025616285774046725 and direct squared norm
is1258.3730920678609, agreeing with the independent formulas.
`R.T@Y-I` has maximum absolute residual9.22e-16 and Frobenius norm9.87e-15.
For the aggregate witness, the transformed within-group coefficient residual
is1.31e-15 and maximum disagreement with M is2.08e-15. These are floating
numerical checks, not formal rational certificates.

Setup took43.04 seconds and the full screen43.80 seconds. No optimizer,
factor fit, loader compilation or native circuit run occurs. PSD positivity
and rank45 constraints remain relaxed; these witnesses do not certify
feasibility or actual official accuracy.

Artifacts: `tmp/exp271/summary.json` stores lower bounds, checks and provenance;
`tmp/exp271/witnesses.npz` stores the winning Y columns, aggregate M and leaf IDs.

```
$env:OPENBLAS_NUM_THREADS='2'
.venv/Scripts/python.exe tmp/github_publish/experiments/exp-271/test_dual.py
.venv/Scripts/python.exe -u tmp/github_publish/experiments/exp-271/dual.py
```

The runner requires a fresh summary. Thirty seeded small examples compare
both dual lower bounds with direct finite grouped least-squares projections,
and independently check pair formulas, inverse identities and aggregate
orthogonality.
