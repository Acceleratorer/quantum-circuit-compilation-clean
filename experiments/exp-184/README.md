---
id: exp-184
title: M15 scratch lifetime and feasible width targets
task: dqi
status: planned
date: 2026-12-23
---

## Hypothesis

Some M15 scratch lifetimes may be disjoint, allowing physical wires to be shared without extra Toffolis. The official interface requires 70 disjoint 12-qubit inputs, so the previous 787-qubit target is impossible.

## Prediction

Expect the conservative allocator to reach at least 899 total wires at peak, saving at most one. Even at 840 wires, expect over 10% further Toffoli reduction to tie the leaderboard at fixed repetition factor.

## Method

Pin the exp-182 M15 hash and export KMX with kickmix. Reserve the 840 syndrome wires and scan the remaining 60 in operation order. Count usage from first gate through unconditional reset, retaining conditional resets conservatively. Report peak allocation, its first location and duration. Cross-check against the official receipt and compute width-dependent mean Toffoli thresholds using exp-183 costs. This is a static screen. Require full verification before promoting any rewrite.

## Status

2026-12-23 preregistered.
