---
id: exp-193
title: Audit arbitrary target words against the chemistry XOR specification
task: dfthcsos
status: planned
date: 2026-12-23
---

## Hypothesis

The documented ANGLE_k map requires the same XOR delta on every target word. The two official traversals sample only one input and its image at each address. Word-dependent controls in exp-192 motivate an independent check.

## Prediction

Expect at least one loader whose action differs from the documented XOR on a one-bit target change. If confirmed, flag the portfolio as a verifier benchmark pending correction.

## Method

Read the competition SCORING_README and scoreinfra/circuits.py. Compare the delta on the required forward input to the delta on zero and on each of 35 individual target bits over every legal address. Recheck counterexamples directly with kickmix, including scratch and phase. Do not change or submit any circuit in this audit.

## Status

2026-12-23 preregistered.
