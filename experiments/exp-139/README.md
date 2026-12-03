---
id: exp-139
title: Refresh public frontier and rank-1 audit
task: all
date: 2026-12-03
status: closed_no_go_no_new_source
---

# exp-139 — Public frontier refresh and rank-1 audit

## Evidence

- Live leaderboard snapshot: `evals/leaderboard-2026-12-03.csv`; rank 1 is **35.16799** (Entangled Team), rank 2 is **35.03188** (Cat with 2 Qubits), and Accelra is **rank 94** at **33.62285**.
- Kaggle submissions `59272114` and `59271837` are both `COMPLETE` at **33.62285** and **33.62172** respectively.
- Public-circuit manifest SHA-256: `3a2bd9f6daeed981a109db7493f7631e063741c036d6a962c4d66faf7740952d`; it has 166 DQI rows. Its best DQI row is `3bfc0146d522` at **305,027,519,333.88153**, 19.37% above the current derived tie target **255,525,221,514.835**. This target rescales exp-120’s 257.362B gate to the live leader score while holding the other portfolio costs, width, and repetition factor fixed; it is not a measured leader DQI cost.
- The latest public analysis notebook SHA-256 is `8f69690c7ddd0db640916ab24bab5f28fdcb6b0189e258e0de124b1d4fd2323c`. Its code explicitly describes itself as a compilation/selection analysis and adds no circuits of its own; saved outputs are empty in the pulled notebook.
- The newly pulled 36-qubit chemistry refit emits DQI `1e6787a01440` and is an archive assembly/refit, not a new decoder. Its generated archive SHA-256 is `45a62e1c3346a7aca1cd598a3398e4f397b4f939dae6599b6d36233a9995f031`.
- The latest public rank-1 team's members expose no new public VQCC kernel through Kaggle CLI; Syed's public portfolio is the already-known 28.71 source-owned baseline.

## Decision

`CLOSED_NO_GO_NO_NEW_SOURCE`. Do not spend another Kaggle submission slot. Reopen only with a source-owned DQI construction near or below the derived `255.525B` common-R gate (or an independently verified terminal leaderboard result above `33.62285`).
