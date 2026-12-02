---
id: exp-123
title: Verify the new light-mu DQI circuit
task: dqi
date: 2026-12-02
status: closed_no_go_score_gate
---

# exp-123 — light-mu DQI verification

This is a metadata-first follow-up to exp-121. The public dataset
`konradbhopenottaken/qcc-light-mu-selector-dqi` contains a new compressed DQI
member with hash `6f292c66...`, distinct from the already audited
`3fb3bafb...` member. This kernel decompresses that member and runs the
unmodified official DQI verifier.

The artifact is compiled-only. It passed the official verifier at Q=900 with
mean 316,113.3539 Toffolis and cost 306,425,274,449.66595, with one value
error and zero phase errors. This is 19.06% above the current source-owned
common-R DQI bill of 257,362,135,701.191 and cannot clear the Top-1 gate.
It is a frontier measurement, not a source-owned build or a submission.
