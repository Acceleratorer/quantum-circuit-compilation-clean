---
id: exp-f213
title: Audit public DQI frontier and identify structural source gap
task: dqi
status: planned
date: 2026-12-23
---

## Hypothesis

The current public DQI frontier may contain an untested circuit below M15, or a source run may reveal a structural reduction path. A hash- and ledger-level audit can identify a legitimate candidate before expensive verifier work.

## Prediction

The public circuit ledger will show no verifier-clean DQI below 300B and no source-owned candidate near the approximately 233B required to tie the current portfolio to rank 1. Any lower-looking claim will be unverified, stale, or a duplicate hash.

## Method

Download and inspect the public `vqcc-combo-candidates` ledger, enumerate DQI hashes, costs, source notebooks and Q values, compare against exp-f182 M15 and the current leaderboard. Inspect checked-in qv2_m4 source run names for untested structural variants. Do not submit or promote an unverified binary.

## Status

2026-12-23 preregistered.
## Results and conclusion

The downloaded public ledger contains 23 unique DQI hashes. The best claim is M15 hash `a245d193` at about 304.626B. Zero unique hashes are below 300B and only three are below 305B. The fixed-other-task cost needed to match the 36.97325 rank-1 snapshot is approximately 233.358B, requiring a 23.34% DQI reduction from M15. The checked-in qv2_m4 source runs contain algebraic probes and incomplete structural experiments, but no complete verifier-ready circuit below M15. No public artifact clears the gate, so no verifier build or submission was justified.

The prediction held. This is a public-frontier audit, not a Top-1 result.

## Status

2026-12-23 closed no-go. Next work must be a new source-level DQI construction with a measured Toffoli reduction, not another public hash scan.
