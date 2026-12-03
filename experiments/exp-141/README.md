---
id: exp-141
title: Screen Hedge Wizardry micro-tweak catalog
task: dqi
date: 2026-12-03
status: closed_no_go_score_gate
---

# exp-141 — Hedge Wizardry micro-tweak catalog

## Evidence

- Public dataset: `manwithacat/vqcc-hedge-wizardry`, Apache-2.0, README SHA-256 `6a61ad9dfdb36b3455def2bbaadf6e83cc8ee29e3618b9afea37b180faae36`.
- The catalog's newest DQI entry is HW-31: a 19-Toffoli GF(2^6) inverse and history-caching integration, reported at **−99.9 mean Toffolis/shot**. HW-32 is a chemistry weight refit with expected GM change about **+0.001%**.
- Applying the published HW-31 saving to the exp-140 Q899 reference (`313,186.63731445314` mean Toffolis) would still leave about `313,086.7373` mean Toffolis and roughly `301.433B` under the same fixed-R estimate, far above the derived `255.525B` source-owned tie target.

## Decision

`CLOSED_NO_GO_SCORE_GATE`. This is a useful catalog of attributed micro-optimizations, but the newest DQI entry is orders of magnitude smaller than the remaining source-owned gap. No circuit was downloaded, executed, copied, or submitted.
