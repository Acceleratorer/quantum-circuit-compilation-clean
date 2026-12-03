# 2026-12-03 — exp-140 JackVD DQI lead audit

- Pulled `jackvd/dqi-dual-moment-decoder` with the Kaggle CLI into the ignored project staging area.
- Read the dataset README and the selected archive's Markdown/JSON receipts with `tarfile`; no downloaded Python or circuit generator was executed.
- Selected archive SHA-256: `939f71bc34fa04d2daba1080083fccddf47f5909bba2a75884406fb9ffd79d70`.
- Q899 circuit SHA-256: `710960df781d936ed4700e894d0a42b0dc438e7714c1ad55d04c4547829ce070`.
- Reported stock result: `301,529,172,643.8008` default cost, `301,529,735,107.29926` matched cost, zero value errors, zero phase errors in 102,400 shots.
- The lead is `1.1469%` below the refreshed public-manifest best, but `18.0037%` above the derived `255.525B` source-owned tie target.
- The linked GitHub generator commit returned 404 through the available Git/API checks. No source-owned rewrite was created and no Kaggle submission was made.

Decision: close as `closed_no_go_source_gate`; preserve the receipt and revisit only with an independently authored implementation that clears the resource gate.

Verification note: the new exp-140 receipt test passes without the Kaggle runtime. Full repository pytest remains blocked during collection by two pre-existing tests that import unavailable `kickmix` (`experiments/exp-005/tools/test_segsim.py` and `tests/test_exp057_phase_compatibility.py`).
