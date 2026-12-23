---
id: exp-f222
title: Black Cat credited portfolio and frontier dataset audit
task: portfolio
status: rejected
 date: 2026-12-23
---

## Findings

Audited the newly listed `prvsiyan/vqcc-frontier-components` and paginated the `lucifer19/black-cat-credited-portfolio` dataset. The frontier-components README reports DQI `304.972B` and invsqrt `59,875.75`, both worse than the active Areeb/M15 portfolio. Black Cat evidence v18 reports invsqrt `74,797.37`, DQI `347.358B`, and chemistry `294.764M`, also far worse.

The Black Cat dataset contains portfolio v16/v17/v18 binaries, but its evidence explicitly identifies them as historical low-score portfolios. None is suitable for submission.

## Decision

No new submission. Keep refs `60321813` and `60322681` pending. The active projected frontier remains Areeb inverse plus M15, about `33.88501`.
