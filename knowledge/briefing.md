---
id: briefing
updated: 2027-01-02
---

# Competition status

## Current scoreboard

AnhBaChaCu (team 17349145, `accelra,finnvnoi`) is **775 / 6,301** at
**34.07063**. Entangled Team leads at **38.59177**, a **4.52114** gap. Our
best submissions, refs 60858121 and 60856815, are COMPLETE at 34.07063.
The latest full leaderboard is captured in the
[receipt](../evals/2027-01-02-live-leaderboard-171848Z.json) and
[CSV](../evals/leaderboard-2027-01-02T171828Z.csv).

## V40 reference costs

| Task | V40 local cost | Current read |
|---|---:|---|
| Invsqrt | 58,449.1058 | Exp-354's 64-bin seed plus one Newton correction exceeds its arithmetic budget by at least 122.45T before cleanup. |
| DQI | 304.235B | 315,295 mean Toffolis at Q=900. Tying 38.59177 with other V40 costs fixed needs about 209.345B, or 216,955 mean Toffolis. |
| Chemistry | 242.174M | Current V40 verifier reference. The latest exact optimizer accepted no loader reductions. |
| Portfolio | 34.0705384 | V40 local verifier estimate; public Kaggle score is 34.07063. |

The best recorded source-owned full portfolio is Exp-065 at 28.71611. V40 is
the public leaderboard incumbent. Keep prize eligibility separate: public
compiled-circuit reuse is allowed for leaderboard/medals, while cash-prize
entries require source-owned Apache-2.0 generators for every submitted circuit.

## Latest evidence

- Exp-450's `fd89f5dc…` phase-correction DQI has a zero-error default panel,
  but one value error on `val-salt-1` and a three-panel mean cost above V40.
  It remains rejected.
- Exp-456's 16-choice candidate has 17 V40-identical members, but the latest
  notebook reuses embedded verification results and the local attempt ended
  without a receipt. It remains unverified.
- Exp-457 refreshed the leaderboard and checked new public kernels. The
  34.07082 phase-correction lead is the Exp-450 hash; the InvSqrt/Chemistry
  optimizer accepts no cost improvements. No new submission was made.

## Current focus

The open line is a source-owned DQI construction with a measured path toward
the 216,955T score-equivalent tie gate at Q=900. Exp-455 verified a shifted
reciprocal identity but rejected direct coefficient division at 299,838T
against an 82,056T reserve. Faster algebraic sharing remains unmeasured; do
not build or submit until a complete reversible cost and correctness plan
clears the gate.

## Start here

- [Current plan](plan.md)
- [Exp-449 paired-BM budget](../experiments/exp-449-paired-bm-budget/README.md)
- [Exp-455 sliding reciprocal update](../experiments/exp-455-sliding-reciprocal-update-screen/README.md)
- [Exp-457 public frontier refresh](../experiments/exp-457-public-frontier-refresh/README.md)
- [Latest Kaggle discussion scan](../literature/2027-01-02-kaggle-discussion-scan.md)
