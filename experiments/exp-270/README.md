# Exp-270: Chemistry B126 additive-gain assignment

The unpenalized assignment improves the necessary unrestricted span floor to
**17.4821679251 mHa**, but the single projected-factor warmstart fails official
accuracy: **error_1 = 1.4029040715 Ha**, **error_2 = 0.1901283150 Ha**.
This is not a valid candidate or a resource-score improvement.

Source: only `dfthcsos/submission.npz` from exp-258, SHA-256
`06e259ba9cfda30b26905149977e8ab8e0bf294247a00de488081d7c73e69e30`.
The original source span floor is 12.3806457738 mHa.

The same 81 initial additive deletion costs as exp-268 are used with a plain
Hungarian assignment, allowing duplicate-slot count to vary. The resulting
target-to-source group mapping is `[0,7,5,6,4,3,2,8,1]`, with five duplicate
slots and 1,129 retained unique leaves. Its initial additive gain is
`0.00015196313281826677`, compared with exp-268's duplicate-prioritized
`0.00022351805805467334`. The one exact greedy removal sequence deletes
14 unique leaves using unchanged exp-264 helpers. Independent QR gives
`0.017482167925146282` Ha versus accumulated prediction
`0.017482167925146397` Ha. This unrestricted tensor-span floor is a necessary
gate and does not certify grouped PSD/rank feasibility.

Setup took 42.29 seconds, exact removals and independent QR 2.84 seconds,
and the full screen 45.20 seconds. The floor is below exp-268's
19.4401551641 mHa, despite requiring two additional duplicate slots.

One bounded warmstart then projects each original group's X factors by
least squares onto its retained unique leaf vectors. Duplicate rows share
coefficients evenly; `H2_I - sum_b W` is preserved for each permuted group.
The angle table and U are rebuilt consistently, preserving the 76 original
one-body angle rows. The fit took 1.98 seconds and official accuracy-only
evaluation took 39.77 seconds. Its gap domain is valid, with Lambda
286.0326795863 Ha, E_gap 9.3624753018 Ha, and lambda_eff 72.5829997486 Ha;
both residual gates fail. No further fitting, optimizer, loader compilation,
full native verification, resource estimate, or submission ran.

Artifacts:

- `tmp/exp270/summary.json`: assignment, removal sequence, measured floor,
  timings, projection residuals, and official warmstart accuracy metrics.
- `tmp/exp270/b126_mapping.npz`: mapping, retained unique IDs, permutation.
- `tmp/exp270/warmstart.npz`: failed projected-factor accuracy experiment.

The mapping preserves source-group ownership and
`(76 + source_leaf_id) % 16 == target_global_row_address % 16`.
The check validates additive optimality, direct costs, the measured assignment,
five duplicates, residue/group contracts, QR agreement, warmstart shapes,
angle remapping, and preserved native offsets.

```powershell
$env:OPENBLAS_NUM_THREADS='2'
.\.venv\Scripts\python.exe -u tmp/github_publish/experiments/exp-270/assignment.py
.\.venv\Scripts\python.exe -u tmp/github_publish/experiments/exp-270/warmstart.py
.\.venv\Scripts\python.exe tmp/github_publish/experiments/exp-270/test_assignment.py
```

The runners require fresh output artifacts; the test expects both stages complete.
