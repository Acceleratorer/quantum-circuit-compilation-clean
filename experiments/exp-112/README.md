---
id: exp-112
title: Paired forward-return ABI completion probe
task: dqi
tests: tests/test_exp112_probe.py
status: closed_no_go_full_build
result: complete law passes; 1,104 T resource charge fails gate
---

# exp-112 — paired forward-return ABI completion probe

This follow-up to exp-110 models the remaining `(C,F)` law,
`q0_(U-3)' * s_(U-3) + s_(U-4)`, across all 16 combinations of `B,C,F,C2`.
It checks both forward and reverse traversal, including phase-debt and scratch
repayment.  The completed algebraic route has zero semantic and round-trip
failures.

The conservative charge is **1,104 T** for four paired blocks in both
directions with two payloads, only **1.91%** of the required **57,861 T**
reduction.  Keep the D80 source frozen: no full build and no submission.

See [`receipt.json`](receipt.json) and the matching
[`evals/2026-12-02-exp112-paired-forward-return.json`](../../evals/2026-12-02-exp112-paired-forward-return.json).
