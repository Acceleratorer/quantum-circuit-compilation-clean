---
id: exp-196
title: Three low bits and streamed high monomials for strict XOR
task: dfthcsos
status: planned
date: 2026-12-23
---

## Hypothesis

Using three low address bits reduces per-output mixed rank to at most seven. Instead of holding all 144 high nonlinear monomials, split the high bits into two smaller groups and synthesize only the high functions needed, measuring them after use.

## Prediction

Expect fewer than 4200 CCX per pass if the cost of generating high-only functions can be shared. Require exact XOR action and official chemistry PASS.

## Method

Screen rank on a 3/8 split. Compare a streamed implementation with the existing 4/7 split. Also test alternate partitions and linear combinations of output columns. Retain the lowest verified strict chemistry build and package with exp-188 inverse and M15.

## Deviations

2026-12-23 the 3/8 split requires 144 high nonlinear monomials. Compare a two-block stream, retaining all degree-two high products and computing higher products in two chunks, including correction terms from both chunks. Reject an over-budget schedule before circuit generation. Also screen all address partitions of size four.

## Status

2026-12-23 preregistered.
