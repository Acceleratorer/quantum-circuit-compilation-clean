---
id: exp-112
title: Paired forward-return ABI completion probe
task: dqi
status: closed_no_go_full_build
tests: tests/test_exp112_probe.py
result: complete law passes; resource gate fails
---

# exp-112 — paired forward-return ABI completion probe

This is the smallest admissible follow-up to exp-110.  It models the retained
paired return selector across all 16 combinations of `B,C,F,C2`, then adds the
source-documented missing `(C,F)` correction:

`q0_(U-3)' * s_(U-3) + s_(U-4)`.

The completed law is exercised in both forward and reverse directions.  The
probe also carries a phase-debt bit and a 12-bit scratch word through the
route and requires both to be repaid by the inverse pass.

## Result

- 16/16 gap states covered.
- Current retained patch exposes exactly one semantic hole: `(B,C,F,C2) =
  (0,1,1,0)`.
- Completed law has zero semantic failures and zero round-trip failures in
  both directions; phase debt and scratch return to their initial values.
- The conservative completion charge is **1,104 T** for four paired blocks in
  both directions (2 payloads), only **1.91%** of the required **57,861 T**
  reduction.  This is a correctness probe, not a saving mechanism.

## Decision

`CLOSED_NO_GO_FULL_BUILD`.  The law is now explicit and reversible, but it
does not provide a five-digit reduction.  Do not patch the frozen D80 source,
launch a full build, or submit from this ABI.

No compiled public circuit, private archive, or external candidate was used as
an input.
