---
id: exp-213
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

Download and inspect the public `vqcc-combo-candidates` ledger, enumerate DQI hashes, costs, source notebooks and Q values, compare against exp-182 M15 and the current leaderboard. Inspect checked-in qv2_m4 source run names for untested structural variants. Do not submit or promote an unverified binary.

## Status

2026-12-23 preregistered.
