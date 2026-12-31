# Milestones

Milestones are outcome gates, not activity logs. Each file states the score target, the evidence required, and the artifact that must be public.

Latest confirmed team score: **34.03365**, ref `60773620`, with the exact archive and source recorded in [exp-364](../experiments/exp-364-avazaku-v4-cx-clean/README.md). The latest 15:56:09 UTC snapshot is rank **469 / 6,163** with leader **38.57265**. This is a public compiled-circuit reproduction, not a source-owned circuit improvement. See the [score receipt](../evals/2026-12-31-exp364-final-score.json), [latest leaderboard receipt](../evals/2026-12-31-live-leaderboard-155609Z.json), [raw snapshot](../evals/leaderboard-2026-12-31T155609Z.csv), and [score milestone](2026-12-31-exp364-score.md).

Latest source-owned rank-1 gate: [2026-12-31 Top-1 rebase](2026-12-31-top1-rebase.md). With the current leaderboard and other component costs fixed, the score-equivalent DQI target is 209.510B, about 217,126 mean Toffolis at Q=900 and fixed R.

Latest public-source audit: [top-2–10 kernel scan](../literature/2026-12-31-top-2-to-10-kernel-audit-145949Z.md), based on the exact official leaderboard roster. It found only two old VQCC notebooks among 29 member handles, neither above the current score. The earlier [leader-source scan](../literature/2026-12-31-leaderboard-source-scan.md) found no public method tied to Entangled Team. The source-owned path remains active.

The later [15:44 UTC completed-kernel output audit](../literature/2026-12-31-completed-kernel-output-audit-154446Z.md) found no archive above the incumbent score; no duplicate or lower-scoring archive was resubmitted.

Exp-358 closed a direct public KMB rewrite port, exp-359 found explicit zero-aware inverse flags in inspected DQI paths, exp-360 closed a public Bezout-Schur port at 305.012B, exp-361 found no reversible resource case for the separate order-17 Schur identity, exp-362 surfaced a marginal public lead, and exp-363/364 recorded public archive scores. Exp-365 now validates the transform semantics on a small sample, but the ≤60-qubit reversible polynomial inverse, invalid-domain guard, full KMB, and cost remain open. A direct exact Kaye–Zalka adaptation exceeds the 900-qubit cap. See the [Top-1 rebase](2026-12-31-top1-rebase.md) and [exp-365](../experiments/exp-365-dqi-halfbezout-bridge/README.md).
