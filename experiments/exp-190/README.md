---
id: exp-190
title: Domain-aware affine replacement of inverse nonlinear gates
task: invsqrt
status: planned
date: 2026-12-23
---

## Hypothesis

Some carry products or controlled swaps may be representable by affine functions of other available wires on the legal input domain. Each such replacement avoids a Toffoli without changing width.

## Prediction

Expect at least one CCX or CSWAP replacement to survive 4096 sample points and at least one to fail on a larger sample. The promotion threshold is one expected Toffoli saved at Q36.

## Method

Extend exp-189 to reduce the CCX product or controlled-swap toggle against all wires excluding the modified target or targets and including the constant. For a controlled swap also allow the invariant XOR of both targets. A failed fit on any valid subset rules out that site's branch-independent replacement. Compare independent branches and larger samples for survivors. Require a default full verifier PASS and cost improvement before promotion.

## Status

2026-12-23 preregistered.
