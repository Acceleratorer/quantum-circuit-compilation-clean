# 2026-12-31 — exp-366 Dialog EEA two-payload screen

Read the v2 arXiv HTML for Khattar et al. and compared its Dialog and direct-division resource claims with the #246 half-Bézout interface pinned by exp-365. The paper supports exact variable-polynomial EEA and direct modular division on one payload, but does not provide the in-place dual-payload operation needed for `P0` and `P1`.

The simple layout is over the 900-qubit cap: one 36-word Dialog, a 36-word active division vector, and the untouched second numerator take 1,068–1,080 qubits before overhead. Dialog plus the complete 35-word payload is 852 qubits only if a fused in-place transform is available. Two independent applications of the paper's 4n² direct-division estimate give a rough 108,864 Toffoli terms under the local 42-term GF(2^12) multiplier, before controls and cleanup; that is not a measured circuit cost. The exact synchronized EEA also cannot directly carry P0 or P1 as Bézout coefficients: doing so breaks its degree-packing invariant.

Decision: stop the literal port. Keep a narrowly-scoped algebraic follow-up for a reversible 35-word dual-payload transform; otherwise return to the verified 316k lineage. No circuit source changed and no submission was made. See [exp-366](../experiments/exp-366-dqi-dialog-two-payloads/README.md) and its [receipt](../evals/2026-12-31-exp366-dqi-dialog-two-payloads.json).

At 2026-12-31 16:33:02 UTC, Kaggle CLI put AnhBaChaCu at 478/6,165 with 34.03365; Entangled Team remained first at 38.57265. The [fresh leaderboard receipt](../evals/2026-12-31-live-leaderboard-163302Z.json) and [raw CSV](../evals/leaderboard-2026-12-31T163302Z.csv) pin that state.
