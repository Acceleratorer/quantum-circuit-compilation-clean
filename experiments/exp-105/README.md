---
id: exp-105
title: Screen codrin18 private-circuits dataset
task: portfolio
status: closed_no_go_score_gate_and_contract
date: 2026-11-30
---

The `codrin18/vqcc-private-circuits` dataset was screened as a possible new
component source. Its inverse-square-root circuit passed the full local verifier
at **129,444.615**, and its DQI circuit passed the 102,400-shot verifier at
**427.297B** with zero observed errors. Both are materially worse than the
current public frontier.

The dataset also contains 19 `angle_k` loaders, while the competition contract
requires 15, so the chemistry member was not verified or packaged. The lead is
closed and no Kaggle submission was made. Full hashes and receipts are in
[`evals/2026-11-30-exp105-private-circuits.json`](../../evals/2026-11-30-exp105-private-circuits.json).
