---
id: exp-170
title: Complete verifier-backed public portfolio assembly
 task: portfolio
status: done
date: 2026-12-22
result: Three individually downloaded public members pass the official verifiers. Their measured geometric-mean score is 33.68276333. This is a reproducible public baseline, not a source-owned Top-1 result.
---

# exp-170 - Complete verifier-backed public portfolio assembly

## Hypothesis

The Apache public-picks dataset has a complete composition that can be verified member-by-member without downloading a large submission archive.

## Method

Downloaded the exact members from `manwithacat/vqcc-apache-public-picks` individually and ran the repository's official verifiers.

- Inverse member `dcbbdc96634a` with full limited-range verifier receipt
- DQI member `480869d9e6ed` with the full 102,400-shot verifier
- Chemistry family `7a7c8759f5ae` with all 15 angle circuits and `submission.npz`

## Results

| task | score | verifier evidence |
|---|---:|---|
| invsqrt | 59,864.640625875174 | PASS, 1,280,000 shots, Q=36 |
| dqi | 304,980,703,516.5587 | PASS, 102,400 shots, 0 value errors, 0 phase errors, Q=900 |
| dfthcsos | 244,109,794.94660446 | PASS, 78,016 shots, Q=405, T=12,862 |

Using the official reference costs, the geometric mean is **33.68276332976644**.

Member hashes are

- `invsqrt.kmb` `dcbbdc96634a0ad25c53a5d696e6157818a03c4d572cfbb27365ad194400227a`
- `dqi.kmb` `480869d9e6ed9f17d94a5aee3a760892b7b7183d11da229b01c8f28a87893f64`
- chemistry `submission.npz` `80d347f9f22827e1f7caa142039db91a8ac9a5a6cafd4951124cf567eb96a44e`

The public score is below the current leaderboard Top 1 of 36.97325. The archive is public lineage and is not treated as a source-owned winning submission.

## Conclusion

The hypothesis held. We now have an independently verifier-backed public portfolio and exact member hashes. It is a strong reproducible baseline, but it does not satisfy the Top-1 objective. The remaining gap is dominated by DQI cost, so further work should target a source-owned DQI reduction rather than micro-optimizing the already strong inverse and chemistry members.

## Status

2026-12-22: all three members downloaded and verified. No Kaggle submission made.
