---
id: exp-191
title: Two-pass chemistry loader affine simplification
task: dfthcsos
status: planned
date: 2026-12-23
---

## Hypothesis

The 1219 valid selection addresses and fixed angle words may let some CCX toggles be expressed as affine functions of other wires on both valid traversals.

## Prediction

Expect at least one removable gate in the 3220-gate loader family, unchanged Q405 and more than 0.001 projected GM gain if a substitution survives.

## Method

Use the pinned exp-175 chemistry assets. Record forward and reverse inputs to each loader, requiring exact restoration. Simulate CCX toggles with bit slices on all 2438 cases and solve for a common affine expression excluding the target. Only allow deterministic value gates. Preserve every measurement and its phase correction. Check candidate words and run the official default verifier before any promotion.

## Status

2026-12-23 preregistered.
