# Exp-274: Chemistry grouped-factor deletion increments

One grouping-aware initial-increment assignment improves the projected-factor
error over exp-270, but still **fails official accuracy**:
`error_1 = 0.3636485150 Ha`, `error_2 = 0.08053878136 Ha`.
This experiment provides no valid candidate or resource score.

Only the exp-258 Chemistry member `dfthcsos/submission.npz` is opened, pinned to
SHA-256 `06e259ba9cfda30b26905149977e8ab8e0bf294247a00de488081d7c73e69e30`.
The reconstructed parent tensor residual is `0.019999999981000067 Ha`.

For each source group, QR of its symmetric-pair dictionary gives the normalized
dual direction v for deleting each leaf. With `a = X.T @ v`, `b = X @ a`,
`c = a.T @ a`, and parent residual Res, exact single-leaf projection changes
squared tensor error by
`2*||b||^2 - c^2 - 4*v.T@Res@b + 2*c*v.T@Res@v`.
The implementation validates all seven deletions in a small random problem
against direct least squares and tensor reconstruction. On the real system,
first selected leaf 1126 has predicted increment
`0.00019669455226675479 Ha^2`, agreeing with direct projection/reconstruction
`0.00019669455226675855 Ha^2`.

The 81 assignment costs sum the required smallest initial increments within
each source group and address residue, without clamping negative increments
or penalizing duplicates. Plain Hungarian assignment gives target-to-source
`[0,2,5,7,8,3,4,6,1]`. One fixed-increment selection retains 1,131 unique
vectors with three duplicate slots and removes 12 leaves. No increment
recomputation or additional permutation trials run. The additive prediction
is `80.12640739 mHa`; this is an approximation to feasible grouped-factor
error, not an unrestricted span floor or a certified lower bound.

The one authorized per-group least-squares projection reuses exp-269.project,
splits duplicate coefficients evenly, preserves native offsets exactly in
this run, and rebuilds U and angle words consistently. Official accuracy is
`error_2 = 80.53878136 mHa`, near the initial additive prediction; one-body
error is `363.6485150 mHa`. Lambda is 296.5180071 Ha, E_gap 4.769807212 Ha,
lambda_eff 52.97090141 Ha, and the gap domain is valid. Both residual gates
fail. Setup plus projection took 42.66 seconds, official accuracy 35.88
seconds, total 78.54 seconds. No optimizer, loader compilation, native
verification, resource estimate, or submission ran.

Sources are in `experiments/exp-274/`. Generated artifacts remain under
`tmp/exp274`: `summary.json`, `mapping.npz`, and the failed `warmstart.npz`. The summary records source/output hashes, all initial
increments and assignment costs, mapping, projection diagnostics, measured
metrics, and timings. The NPZ mapping records selected and removed IDs.

```powershell
$env:OPENBLAS_NUM_THREADS='2'
.\.venv\Scripts\python.exe -u tmp/github_publish/experiments/exp-274/screen.py
.\.venv\Scripts\python.exe tmp/github_publish/experiments/exp-274/test_screen.py
```

The runner requires a fresh summary; the test expects completed artifacts.
It checks the formula against direct reconstruction, assignment optimum,
additive cost, group/residue/unique mapping, source/output hashes, exact
angle remapping, tensor shapes, and preserved native offsets.
