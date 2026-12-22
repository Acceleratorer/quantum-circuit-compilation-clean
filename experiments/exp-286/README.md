# Exp-286: Bounded alternating quantized-grid / weight-only optimizer

This H2-only feasibility probe alternates the existing exp-283 weight-only
model and the unchanged exp-282 exact grid proposal mechanism. It starts at
exp-284's183.344223119 mHa checkpoint. It is launched as one hidden bounded
process; no service, restart or automatic resume is installed.

The run **completed four cycles / eight phases** at its cycle limit. Direct
error decreased from183.344223119 to **160.244434742 mHa**. Global time after
setup was595.13 seconds; setup took37.79 seconds. The worker has exited.
The final cycle still improved error by2.439433217 mHa, so this is not a
convergence or infeasibility result. The20 mHa gate remains unmet.

| Complete cycle | Direct error, mHa |
|---|---:|
|1|172.096467870|
|2|165.991305106|
|3|162.683867959|
|4|160.244434742|

`tmp/exp286/summary.json`, `manifest.json` and `history.json` preserve the
terminal evidence. Final body SHA-256 is
`46b26fea566fea5f6f29c550bcdb6fc6cbe921e879c800d1c82b24df553cf0d7`.
No full metrics or compilation followed. Exp-288's later optional selector
addition to exp-282 occurred only after this run completed; this experiment
used the helper hash pinned in its original manifest.

At most four cycles execute in W-then-grid order:

- W phase: at most200 L-BFGS-B iterations /120 seconds; words and U fixed.
  Each phase resets optimizer history and derives a fresh RMS weight scale.
- Grid phase: at most60 accepted integer moves /90 seconds; W fixed.
  Seeds286 through289 are used. The same512-coordinate ranking /128 exact
  proposals as exp-282 is retained, keeping exp-285's separate ranking
  experiment out of this comparison.
- Global wall budget:900 seconds after initial reference setup, including
  phase checks and checkpoints. Guards reserve time for direct verification.
- Stop at a verified20 mHa checkpoint, or after two complete consecutive
  cycles each improve direct error by less than1e-5 Ha.

The body source SHA-256 is pinned to
`0fe26d7b732efec46a07c5456931e7495833852886d3208ed4a9142a77d77d5e`.
The fixed current baseline SHA is
`06e259ba9cfda30b26905149977e8ab8e0bf294247a00de488081d7c73e69e30`;
the fixed symmetric-pair target SHA is
`ebf93a164b67d5e2aed426c0302c9cedb0a7ccb785c394e71d2cf0653ab9814e`.
The official reference loader supplies the baseline's fixed symmetry shift.
Source and helper hashes are checked between phases and at checkpoints.

Every retained checkpoint has a directly reconstructed dense tensor error
strictly below the prior best. W-phase progress is checked and saved every
ten iterations and again on any clean time guard, preserving intermediate
best progress. Grid phases use the helper's complete independent redecode
and dense reconstruction, followed by another direct phase check. Words/U
must remain identical during W phases, W must remain identical during grid
phases, and the source file remains immutable.

`best_body.npz` is updated through an atomic temporary-file replacement;
manifest/history JSON writes use the same pattern. History records phase
settings, checkpoint hashes, direct errors and complete-cycle improvements.
The manifest records runner/helper/source hashes, PID, UTC start time,
two-thread BLAS setting and all budgets. Logs are `stdout.log` / `stderr.log`.

This execution was launched hidden with Windows venv shimPID19196 at
`2026-12-22T02:55:08.2321791Z`. The actual worker is **PID7200**, created at
`2026-12-22T02:55:08.375152Z`. Its application initialization timestamp is
`2026-12-22T02:55:10.345312+00:00`; `manifest.json` records that timestamp and worker PID.
`launch.json` additionally records the shim and independently observed worker
process creation time. Verify the PID and start time together when monitoring.

Run the small tests from the workspace root:

```
$env:OPENBLAS_NUM_THREADS='2'
.venv/Scripts/python.exe tmp/github_publish/experiments/exp-286/test_alternate.py
```

Tests construct an independent small direct tensor target and verify monotonic
direct W checkpoints, immutable words/U in W phases, frozen W in grid phases,
and source-array preservation. Python compilation also passes. Production
launch uses `Start-Process -WindowStyle Hidden`, redirected logs and the
workspace virtual environment. The runner refuses an existing manifest;
reproduction requires a fresh experiment output, not resuming this run.

All outputs are body-only research artifacts. No identity-offset adjustment,
one-body accuracy, lambda, score, loader compilation, full metric or native
circuit verification is attempted by this runner, even if the H2 gate passes.
