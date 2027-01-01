# 2026-12-31 — DQI encoder progress

Exp-393/400/401 now have separate Q=78 branch-domain circuits for all seven BM cases. Exp-400 uses a streamed inverse to bring p=0,q=0,w!=0 from a direct Q=97 attempt down to Q=78. Exp-401 checks 64 p=0,q!=0 cases and makes no off-branch identity claim. The hybrid branch checks pass against the BM model with clean scratch and zero phase flips. See the [branch experiment](../experiments/exp-393-dqi-state-oracle/README.md), [Exp-401](../experiments/exp-401-p0-qnonzero/README.md), and per-branch JSON receipts.

Exp-398 and Exp-399 test a separate streaming route. Exp-398 computes the first state and next discrepancy ratio at Q=77 and 201 static T. Exp-399 applies the controlled update after S1 at Q=77 and 292 static T; 24,834 structured cases match the BM model. Exp-403 composes the complete S2 update on the old-L=0 branch at Q=78 and 351 static T; across 28,930 cases it preserves S3, cleans B1, and has zero phase flips. L=1/L=2 S2 updates and S3 remain pending. See [Exp-398](../experiments/exp-398-bm-streaming-schedule/README.md), [Exp-399](../experiments/exp-399-bm-streaming-second-step/README.md), and [Exp-403](../experiments/exp-403-bm-streaming-third-step/README.md).

Exp-404 audited composition and reproduced an off-branch counterexample: all seven branch sources rebuild the pivot-ratio prefix, and Exp-401's q!=0 divider is not q=0-safe. The branch circuits need one shared prefix and reversible suffix dispatch; no impossibility result is claimed. See [Exp-404](../experiments/exp-404-bm-branch-composition/README.md).

Exp-406 supplies an independent in-place Q=78 decoder from pivot-ratio code to the four input symbols at 2,734 static paid Toffolis. Its closed-form BM-state-to-pivot-code formulas match 768 checked states, but that bridge is only classical so far; no complete BM-state encoder is claimed. See [Exp-406](../experiments/exp-406-pivot-code-decoder/README.md).

Exp-405 adds separate S2 updates for old L=1 and old L=2. The L=1 circuit fits Q=78 at 790 static paid Toffolis over 28,668 structured cases; L=2 fits Q=77 at 472 static paid Toffolis over 12,286 cases. Both match the BM state, preserve pending S3, clean borrowed scratch, and have zero phase flips. A universal selector combining these with Exp-403's old-L=0 circuit is not implemented. See [Exp-405](../experiments/exp-405-bm-streaming-third-branches/README.md).

Composition of branch rewrites, L=1/L=2 S2 updates, the S3 update, and complete DQI input cleanup remain open. No DQI candidate has been submitted from these experiments.
