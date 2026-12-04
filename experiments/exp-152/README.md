---
id: exp-152
title: Current DQI and chemistry lead screen
task: portfolio
date: 2026-12-03
status: closed_no_go_no_submit
---

# exp-152 — Current lead screen

## Findings

- `jackvd/dqi-dual-moment-decoder` is verifier-clean but not competitive for the current portfolio: the full 70-moment circuit reports **414,662,404,876.89** at Q=953, and the paired Q899 circuit reports **768,739,911,446.18**. The current portfolio DQI is about 306B.
- The local v156 source package is incomplete for a fresh rebuild: its pinned `builder580.zip`, `leader_dqi_gen_2026-11-20.zip`, and `atakan_release.zip` inputs are absent. The attempted build stopped before source emission; no circuit was produced.
- The latest Areeb chemistry archive passed the official chemistry verifier at **244,297,358.4074**, but the pending exp-151 archive records **244,297,118.60**, so the new archive is worse and was not submitted.
- Kaggle submission **59309388** is terminal `COMPLETE` at **33.62341**; the latest cached leaderboard snapshot has rank 1 at **35.26648**.

## Decision

No submission and no large build. Reopen only with a DQI construction materially below the current ~306B member cost or a source-complete replacement with a measured advantage.
