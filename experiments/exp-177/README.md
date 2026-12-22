---
id: exp-177
title: Guard five V6 carry rotations on their compute predicates
task: invsqrt
status: planned
date: 2026-12-22
---

## Hypothesis

Each of five conditional T gates on q34 follows a reset and writes guarded by a single classical bit. If the write is skipped the rotation acts on zero. Skipping it explicitly should reduce mean T count.

## Prediction

At Q36 and unchanged mean Toffolis, predict 1.0 to 1.5 fewer T gates per shot, saving 9 to 13.5 cost units and gaining roughly 0.002 GM. Reject on any phase, register or workspace failure or no expected savings.

## Method

Validate the reset and conditional writes, wrap each rotation with PUSH_CONDITION and POP_CONDITION, and keep all original HMR and phase corrections. Compare to V6 on a matched seed of 175 for 8192 inputs at 64 shots each, then run the default verifier if improved.
 
## Status

2026-12-22 preregistered.
