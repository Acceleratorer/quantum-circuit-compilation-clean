---
id: exp-205
title: Exchange recomputable high products for complete masked controls
task: dfthcsos
status: planned
date: 2026-12-23
---

## Hypothesis

The last five omitted products in ten exp-200 loaders can be restored in batches. Compress each batch of output operands together with the controls for omitted products. Temporarily erase recomputable high products via HMR and restore them between batches.

## Prediction

At least four loaders improve over exp-204 and the total falls below 3660 CCX per pass at Q405. Reject any change failing full XOR, phase, alternate word or verifier checks.

## Method

Measure ranks of operand demands modulo the first cache and identify inexpensive high products independent of those demands. Group outputs by their dependence on the last five products and share cached functions across groups where possible. Reuse the verified exp-204 components elsewhere. Require default chemistry verification and hash-based portfolio assembly for any promoted result.

## Status

2026-12-23 preregistered.
