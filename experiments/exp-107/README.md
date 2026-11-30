---
id: exp-107
title: Screen latest public frontier and private DQI candidate metadata
task: dqi
status: closed_no_go_score_gate
date: 2026-12-01
tests: Kaggle CLI dataset metadata; published verifier receipts; no new submission
---

# exp-107 — latest public frontier screen

This is a metadata-first screen of the latest public releases. It checks whether any newly published DQI candidate is close enough to the current rank-1 cost gate to justify a full download, official verification, or submission.

## Evidence

- Live leaderboard checked with Kaggle CLI: rank 1 `34.95734`, `Cat with 2 Qubits`.
- Public v44 frontier receipt: `pablodiegoo/google-quantum-compilation-verified-circuits-atlas`, archive version v44, official score `33.32754` (submission `59147462`).
- v44 DQI `6f78ecdd`: 900 qubits, multi-salt safe, cost `305,033,672,024`.
- v44 gate: `257,362,135,701.191`; public DQI is `18.5231%` above it.
- Private-candidate dataset `manwithacat/vqcc-private-dqi-candidates` lists DQI `3c03fa53dd86`: 889 qubits, local cost `317,508,715,032.3`; it is `23.3704%` above the gate.
- The same private dataset's generator note says the DQI is rebuilt byte-for-byte from Matt Liston's published generator; it does not provide a near-gate construction.

## Decision

Close this screen as no-go. Do not download the 1 GB public DQI or launch a private kernel for the 317.5B candidate. Reopen only when a source-owned or reproducibly attributed DQI is near `257.362B` or below, or when a new source method has a quantified reduction of at least `15.6%` from the current public frontier.
