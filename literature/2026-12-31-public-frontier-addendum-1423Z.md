# VQCC public frontier addendum — 2026-12-31 14:23 UTC

Follow-up to the [14:12 frontier rescan](2026-12-31-public-frontier-rescan-1412Z.md). The leaderboard remains led by Entangled Team at `38.57265`; T-Hans7 remains at `34.03347` in the latest downloaded snapshot. Exp-364 ref `60773620` was still `PENDING` at 14:23 UTC. No additional Kaggle submission was made.

## New runs after 14:12

- **Youdai0429, Phase-Sharing Fork Check** (`14:07:40 UTC`): latest run remains `RUNNING`, with no output archive or partial logs. The source is an attributed Atakan Carry Paths V4 fork. It claims an expected InvSqrt saving of `3/128` Toffoli per shot and 2,876,871 fewer DQI instructions, and requires two full verifier panels to pass. The source also reports 11 failures for its baseline DQI on a deliberately difficult 4,864-shot panel; this is a stress warning for that circuit family, not yet an exact hash match to exp-364. Do not submit until the run supplies an archive hash and full reports. [Notebook](https://www.kaggle.com/code/youdai0429/34-03365-phase-sharing-fork-check)
- **Manwithacat, The Real $150K Was the Friends We Made** (`14:10:49 UTC`): output archive SHA-256 `415fe0e6242b054ffd503ab787c680ecc8f71a762d7cb2c10470b1caab56571f`, 18 members, CRC PASS. Its reported geometric mean is `34.03339936`, below our confirmed `34.03347`. The DQI risk estimate has 25 failed draws out of 48; chemistry margin is also near the threshold. Its verifier evidence is reused from exact-byte reports, with zero checks run in this output. Do not submit. [Notebook](https://www.kaggle.com/code/manwithacat/the-real-150k-was-the-friends-we-made)
- **Banany338, VQCC 33.643 Explained** (`14:11:24 UTC`): educational cost and lineage write-up; its score is below the current portfolio and it adds no candidate archive.

## Discussion search

`kaggle forums topics list --search 38.57265 --category competitions` returned no topics. Searching `Entangled Team` surfaced prior RezOps briefings through 2026-12-30 and Tony Li's 2026-12-22 hypothesis post, but no 2026-12-31 public explanation of the current leader's method. This is a title/content search result, not proof that no private or unpublished method exists.

## Decision

Keep exp-364 as the only new account submission under evaluation. Hold the remaining daily submission until Kaggle resolves ref `60773620` and the phase-sharing run finishes. The current confirmed gap to Top 1 is `4.53918` points; no fresh public run explains the leader's method or closes a material portion of that gap.

## Method

Read-only Kaggle CLI scan of competition kernels, status, and outputs. The Manwithacat and Youdai artifacts were staged under ignored `tmp/` paths; no third-party archive was added to the repository.
