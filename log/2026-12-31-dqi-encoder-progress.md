# 2026-12-31 — DQI encoder progress

Exp-393 now has Q=78 isolated pivot-code rewrites for p=0,q=0,w=0 and p=1 through p=4. Exp-400 brings p=0,q=0,w!=0 from a direct Q=97 attempt down to Q=78 with a streamed inverse. All selected branch checks pass against the BM model with clean scratch and zero phase flips. See the [branch experiment](../experiments/exp-393-dqi-state-oracle/README.md) and per-branch JSON receipts.

Exp-398 and Exp-399 test a separate streaming route. Exp-398 computes the first state and next discrepancy ratio at Q=77 and 201 static T. Exp-399 applies the controlled update after S1 at Q=77 and 292 static T; 24,834 structured cases match the BM model while S2:S3 remain pending. See [Exp-398](../experiments/exp-398-bm-streaming-schedule/README.md) and [Exp-399](../experiments/exp-399-bm-streaming-second-step/README.md).

The p=0,q!=0 branch, composition of branch rewrites, third/fourth streaming updates, and complete DQI input cleanup remain open. No DQI candidate has been submitted from these experiments.
