---
checked_utc: 2026-12-03
---

# exp-139 — frontier refresh and rank-1 audit

The live leaderboard snapshot records rank 1 at 35.16799, rank 2 at 35.03188, and Accelra at rank 94 with 33.62285. Both prior submissions are terminal: 59272114 scored 33.62285 and 59271837 scored 33.62172.

The refreshed Apache public-circuit manifest contains 166 DQI entries; the cheapest listed DQI is 3bfc0146d522 at 305,027,519,333.88, versus the current derived tie target of 255,525,221,514.835 (19.37% above the target). The target rescales exp-120’s gate to the current leader while holding the other portfolio costs fixed. The new `the-real-150k-was-the-friends-we-made` notebook has no saved outputs and states that it is a compilation/analysis, not a circuit generator. New kernels pulled on 2026-12-03 either audit or assemble known public components; the 36-qubit chemistry refit still uses DQI 1e6787a01440. The rank-2 team's public kernel search likewise exposed no new eligible decoder source.

Decision: close exp-139 without a submission. Reopen only on a new source-owned DQI construction near the gate.
