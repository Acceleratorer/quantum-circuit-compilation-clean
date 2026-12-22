---
id: exp-204
title: Optimize alternative splits for streamed address products
task: dfthcsos
status: planned
date: 2026-12-23
---

## Hypothesis

Exp-201 fixes the low basis for split products. Any two independent linear combinations of the two original low factors also suffice when the paired high coefficients are transformed accordingly. Dynamic programming can choose the cheapest sequence.

## Prediction

Save at least eight CCX across the four loaders relative to 3716 at Q405. Target local GM above 33.015.

## Method

Enumerate the six ordered bases of each two-dimensional low span. Allow a one-product direct step or a two-product split. Assign the high-high term to the first split product. Correct low-only residuals in the final batch. Optimize encoding transitions with shortest paths and reorder independent emissions in each block. Apply the same full XOR, phase, probe, verifier and archive gates as exp-201.

## Status

2026-12-23 preregistered.
