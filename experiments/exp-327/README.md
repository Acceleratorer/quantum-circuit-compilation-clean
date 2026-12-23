# Exp-327: public 33.93702 InvSqrt with incumbent Chemistry

The public notebook `lijiancheng123/33-93702-lb-1-public-notebook-33-rotations` exposes a new `invsqrt.kmb` (`064a11…`) that independently passes the official verifier over all 3,133,452 legal inputs at one shot each. Its cost is `58,597.547163981886`, lower than the retained exp324 InvSqrt (`58,696.253577071926`).

The public archive's Chemistry NPZ was independently checked and is slightly worse than the retained Chemistry (`244109795.1810493` vs `244109794.9368852`), so this candidate replaces only `invsqrt.kmb` in the exp324 archive. The other 17 members, including `dqi.kmb`, remain byte-for-byte unchanged and opaque.

Candidate archive SHA256: `031cf377226ac23a7536495d132e71ebb6a3764d42f83a062aea41f440b30cf4`.

Independent receipts and member audit are in `evals/2026-12-23-exp327/`. Kaggle submission is deferred until the daily quota reset; no leaderboard score is claimed until Kaggle accepts it.

Dry-run:

```powershell
.\.venv\Scripts\python.exe tmp/github_publish/experiments/exp-327/submit_candidate.py
```

Execute after quota reset:

```powershell
.\.venv\Scripts\python.exe tmp/github_publish/experiments/exp-327/submit_candidate.py --execute
```
