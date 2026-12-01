---
id: exp-116
title: Public source lead audit after exp-115
task: dqi
status: closed_no_go_public_source_audit
date: 2026-12-02
---

# exp-116 — Public source lead audit

This was a bounded audit of newly pulled public Kaggle material. It found no
source-owned DQI construction with a quantified path to the current gate.

- `alexchilton/uncompute-dqi-port` publishes a complete Apache-2.0 BM decoder
  source tree, but its certified circuit is `Q=1837`, `442,397T`, so it is not
  an eligible frontier candidate without a new width/depth design.
- `davidpiln/acc1-one-shared-denominator-for-a-dqi-decoder` claims `31,600T`
  on an incomplete different decoder at `+24Q`; exp-098 already shows that
  the shared scale is present in QV2 and the optimistic transfer still misses
  the gate.
- The current public 33.4x notebooks are portfolio assembly/refit work or
  reuse the known `3fb3bafb` DQI.

No private build or Kaggle submission was launched. See the machine-readable
receipt in `evals/2026-12-02-exp116-public-source-audit.json`.
