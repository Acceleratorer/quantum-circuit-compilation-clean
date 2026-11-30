# 2026-12-01 — exp-106 v156 public release audit

The Kaggle leaderboard was checked with the CLI: rank 1 was `34.95734`.
The public Diana notebook was pulled and its output plus the three generator
archives were inspected. Its source-owned DQI line is the previously measured
`1abd01d...` circuit at `339.035B` common-R verifier cost. The live tie gate is
`257.362B`, so this lead misses by `31.7347%`.

The source packages were also tried locally. Windows-only execution stopped on
Linux dependencies (`fcntl`, `os.sched_getaffinity`) and one escaped JSON path.
That does not change the already recorded Kaggle Linux source screen. No
kernel was launched and no submission was made.
