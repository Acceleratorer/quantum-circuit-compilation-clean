# 2027-01-02 — Exp-458 frontier refresh

## Capture

- Kaggle CLI leaderboard archive timestamp: 2027-01-02 17:54:23 UTC.
- Ranked rows: 6,302.
- AnhBaChaCu: 793 / 6,302 at 34.07063.
- Entangled Team: 38.59177; gap: 4.52114.
- Refresh at 18:08:52 UTC: 794 / 6,302 at 34.07063; leader and gap unchanged.
- Submission ref 60876679 was still `PENDING` at 18:08:42 UTC and had no public score.

## Commands

```powershell
kaggle competitions leaderboard google-verifiable-quantum-circuit-compilation --download --path <staging> --quiet
kaggle competitions submissions google-verifiable-quantum-circuit-compilation --format json --page-size 3
kaggle kernels list --competition google-verifiable-quantum-circuit-compilation --sort-by dateRun --page-size 200 --format json
kaggle kernels list --competition google-verifiable-quantum-circuit-compilation --user <handle> --page-size 100 --format json
```

The Kaggle leaderboard archive was parsed with Python's standard-library
`zipfile` and `csv` modules. The latest-run query returned 100 notebooks; none
belonged to current top 2–10 member handles. Owner-scoped results and model
checks repeated only already-recorded older VQCC material. See [Exp-458](../experiments/exp-458-public-frontier-refresh/README.md)
and its [receipt](../evals/2027-01-02-exp458-public-frontier-refresh.json).

## DQI screen

The new literature note prices an independent-shift reciprocal upper-bound
proxy at 93,555T versus the 82,056.065T reserve. Because the source count is an
algebraic upper bound and the field-product mapping is not a reversible gate
count, this does not reject the algorithm; it shows that no pass has been
certified. No verifier run or Kaggle submission was performed for Exp-458.
