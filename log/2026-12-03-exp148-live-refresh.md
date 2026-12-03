---
checked_utc: 2026-12-03
---

# exp-148 — live leaderboard refresh and queue decision

Kaggle CLI reports 4,124 ranked teams: rank 1 is 35.26648 (Entangled Team), rank 2 is 35.03188, and Accelra is rank 375 at 33.62285. The gap is 1.64363 score points. Submission 59272114 remains COMPLETE at 33.62285; 59271837 remains COMPLETE at 33.62172.

Rescaling the fixed-component exp-120 tie gate to the live rank-1 score gives a derived DQI target of 253,390,350,619.138 (Q=890, fixed repetition factor: 266,619.833 mean Toffolis). This is a score-equivalence calculation, not a measured leader component. The cheapest refreshed public DQI remains 305,027,519,333.882, or 20.38% above the target.

The current kernel index contains recent portfolio assembly, chemistry, audit, and public decoder work, but no complete source-owned decoder with a quantified resource point near this gate. The large-build and submission queues stay closed.

Decision: CLOSED_NO_GO_NO_NEW_SOURCE. Reopen only after a complete source-owned decoder design passes a small resource screen near the gate, then official verification.
