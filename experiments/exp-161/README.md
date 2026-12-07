---
id: exp-161
title: Live public frontier refresh and decoder lead screen
task: portfolio
date: 2026-12-08
status: closed_no_go_public_screen_no_submission
---

# exp-161 - Live frontier refresh

## Snapshot

The Kaggle CLI leaderboard archive downloaded on 2026-12-08 reports:

| Row | Team | Score |
|---|---|---:|
| 1 | Entangled Team | 35.49916 |
| 2 | Z³C¹oherence | 35.43960 |
| 3 | Cat with 2 Qubits | 35.03188 |
| 283 | Accelra | 33.62521 |

The retained best submission is `59457888`, terminal `COMPLETE`, score `33.62521`.

## Public source screen

- `prvsiyan/vqcc-frontier-components`: DQI `0af13d33`, inverse `19ac00a3`, and the current chemistry lineage; no new component.
- `areebbb/qai-trim-the-loader-tune-the-circuit-33-62521`: official chemistry PASS at `244258684.73074841`, Q=405, T=12,870; its archive is the retained best portfolio.
- `goodpjw2008/qcc-past-the-one-norm-kink-lb-33-62521`: same frontier chemistry/DQI family; no DQI reduction.
- `pablodiegoo/google-quantum-compilation-verified-circuits-atlas`: same public frontier components.
- `markbarney/vqcc-decoder-private-salt-odds`: candidate B has a slightly lower zero-failure DQI bill (`305.023B`) but a measured `0.2629%` expected salt penalty, so it is not a stable improvement over the retained archive.

## Gate

Holding inverse and chemistry fixed, matching the live rank-1 score would require DQI cost at or below about `259.226B`, a further `15.0%` product reduction from the current `305.027B`. No downloaded public artifact supplies that reduction.

## Decision

No submission was made. Reopen only for a source-owned DQI decoder measured at or below the gate, or a complete archive with a score above `33.62521`.

### Additional Dec 7 kernel sweep

A second date-sorted sweep checked the newest public notebooks: `qiuqiuh/qcc-33-62521-verified-frontier-portfolio` (33.62521, same archive), `ghazarosbarseghyan91/vqcc-eda-errors-ablation-explainability-etc` (33.62521, analysis of the same frontier), `forgottenl5/vqcc-notes-salt-checks-femoco-frontier-map` (33.62343), `zhurunda/vqcc-verified-sota-portfolio` (33.62347), and `varianceofx/vqcc-36-qubit-chemistry-v74` (33.62112). None adds a lower DQI circuit or a complete better portfolio.
