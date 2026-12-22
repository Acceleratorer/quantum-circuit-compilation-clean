---
id: exp-185
title: Commuting nonlinear gate pairs on M15 and V11
task: all
status: planned
date: 2026-12-23
---

## Hypothesis

An identical pair of involutions can be removed when intervening gates commute with both. This may reduce Toffoli cost without changing width.

## Prediction

Expect at least one pair on M15 and fewer than 10 on V11. A zero count rejects this particular local optimization on that circuit.

## Method

Scan the pinned KMX exports of M15 and V11. Match unconditional CCX by unordered controls and fixed target, CCZ by unordered triple. Invalidate a pending pair if its controls are written or its target is read. Treat all operands of measurement, swap and unsupported operations as both read and written. Retain unconditional candidates across guarded operations only if they commute. Report disjoint matches and verify any promoted rewrite with the official verifier.

## Status

2026-12-23 preregistered.
