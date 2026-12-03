# 2026-12-03 — current public lead screen

## Result

The live Kaggle CLI still reports the user's best completed submission as `33.62285` (`ref 59272114`). The checked leaderboard snapshot has rank 1 at `35.16799`, so the gap is `1.54514` score points.

The newest public kernels were screened by metadata and notebook source. The 33.62335 cluster is portfolio assembly, chemistry-only optimization, or audit work. It reuses the known DQI artifacts. Tony Li's older public source build reproduces DQI `4b572141` and does not provide a new resource result near the current gate. No complete source-owned DQI lead was found.

## Decision

Keep the large-build and submission queue closed. A new build becomes justified only after a public source gives a complete decoder design whose projected `Q²T` is at or below the derived `255.525B` source-owned gate, or after a small local proof establishes an equivalent reduction.
