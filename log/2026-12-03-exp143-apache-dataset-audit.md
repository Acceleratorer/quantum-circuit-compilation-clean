# exp-143 — Apache dataset audit

## Commands

- `kaggle datasets files manwithacat/vqcc-apache-public-circuits --page-size 200 --format json`
- `kaggle datasets download ... -f manifest.csv`
- `kaggle datasets download ... -f vqcc_picks.py`
- `kaggle datasets download ... -f leaderboard/leaderboard_summary.csv`

## Result

The dataset catalog has 10,469 files and 824 manifest rows. The best DQI pick is `3fb3bafb43fe`, Q=900, local zero-failure cost `305.022B`. The current derived source-owned gate is `255.525B`, so the pick misses by `19.3707%`. The helper's `33.6231664294848` is only a projected local GM.

## Decision

No build, verifier run, or Kaggle submission. Retain the manifest and picker hashes in the evaluation receipt; continue only with a source-owned DQI route that clears the gate.
