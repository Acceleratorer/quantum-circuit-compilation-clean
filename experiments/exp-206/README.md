---
id: exp-206
title: Select omitted products and align adjacent encoding batches
task: dfthcsos
status: planned
date: 2026-12-23
---

## Hypothesis

The ten exp-205 masked loaders can reduce encoding changes by selecting which products to omit and aligning the linear equations for adjacent batches. Two batches can keep a column unchanged whenever their combined constraints on that column are consistent.

## Prediction

Improve six loaders and save at least 25 CCX against 3653 at Q405. Target local GM above 33.14. Reject any change failing exact XOR and phase checks.

## Method

Inspect the final eight masked functions for independent products and shared factors. Search for partitions with fewer changes using exact binary linear systems, including an initial unencoded batch and a terminal batch with phase repair. Reuse the exp-205 compiler, pinned components, checks and portfolio tools. Run the default chemistry verifier for an improved candidate.

## Status

2026-12-23 preregistered.
