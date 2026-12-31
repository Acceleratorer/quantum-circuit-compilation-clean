# Exp-389: current rank 2–10 public artifact refresh

## Outcome

The 2026-12-31 20:21:18 UTC leaderboard snapshot has 6,180 ranked teams. Ranks 2–10 are shown below. Rank 3 rose from 37.25066 in exp-377 to 37.44022; its team roster is unchanged. The same snapshot has a leader score of 38.57265; the current team best is 34.03365.

I refreshed public owner inventories for all 29 listed members, checking the latest 100 kernels, datasets, and models for each account. The 87 responses, captured from 20:24:38 to 20:30:50 UTC, match the corresponding complete owner inventories from exp-376/377: **zero new or updated items**. No current rank 2–10 score source or usable new component surfaced.

| Rank | Team | Score | Leaderboard usernames |
| ---: | --- | ---: | --- |
| 2 | Cong Lu | 37.68415 | `congluml` |
| 3 | Z³C¹onverG¹ence | 37.44022 | `cudacoding`, `guoqingu`, `honganzhu`, `shanzhong8`, `yannan90` |
| 4 | Md Boktiar Mahbub Murad | 37.16557 | `mbmmurad` |
| 5 | VAGO Superposition | 37.02372 | `dariushennekeuser`, `davidgolchinfar`, `deepmount` |
| 6 | Yicheng/Taisei/Angus/Thembones | 36.91755 | `andrew60909`, `danishlynxthembones`, `taiseiu`, `yichengguang` |
| 7 | insane in the m-brane | 36.90830 | `humesze` |
| 8 | Quantum agent | 36.87934 | `marisyn`, `muran169633`, `pengyan`, `wscmisx`, `yanzhou06` |
| 9 | Slow and Steady | 36.82152 | `masasato1999`, `paritoshtripathi5`, `ttyn4519`, `yash9439` |
| 10 | Quantum Leap | 36.73633 | `mrmldjr`, `orionch`, `rasheeed`, `williamwu88`, `xiaomaguo` |

## Previously found VQCC artifacts

The only relevant public sources from the prior rank 3–10 sweep remain old milestone releases:

- [ThemBones milestone notebook](https://www.kaggle.com/code/danishlynxthembones/gift-from-thembones-vqcc-31-67924) was last run on 2026-11-20 and labels its portfolio 31.67924, below the team's current 36.91755. Its two attached datasets declare Apache-2.0.
- [Slow and Steady milestone notebook](https://www.kaggle.com/code/paritoshtripathi5/vqcc-milestone-submission-slow-and-steady) was last run on 2026-11-20. It copies an older pinned archive and checks its hash; it has no overall score label or verifier run. Its attached dataset declares Apache-2.0.
- Exp-376's inventory for current rank 2 owner `congluml` found no public kernel, dataset, or model. This refresh returned no new owner artifacts for that account.

Neither older artifact evidences its team's current score. The full prior findings and source metadata are in [exp-377](../exp-377-ranks3-10-public-artifact-search/audit.md) and [exp-376](../exp-376-cong-lu-public-artifact-search/audit.md).

## Reproduction and evidence

The full public leaderboard ZIP and raw owner responses are retained locally and ignored by Git to keep the shared diff light. The Kaggle ZIP member has a colon in its filename, so the refresh helper reads it directly with Python's `zipfile` module. [`eval_receipt.json`](eval_receipt.json) records the archive and response hashes, owner roster, query window, and item-by-item comparison with exp-376/377. [`run.log`](run.log) records the exact CLI commands and counts. The sweep checks the first 100 public entries returned for each owner, so this is a bounded search. No circuit archives were downloaded, no verifier was run, and no submission was made.

Recompute the comparison from captured responses with:

```powershell
py -3 experiments\exp-389-rank2-10-public-refresh\refresh_inventory.py
```

Pass `--refresh` to rerun the 87 Kaggle owner-list queries against current public listings. The script reads the existing leaderboard ZIP; rerun the leaderboard download command from `run.log` first if a newer snapshot is needed.
