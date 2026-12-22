---
id: exp-207
title: Compress high address values using future truth-table demands
task: dfthcsos
status: planned
date: 2026-12-23
---

## Hypothesis

The four largest loaders may need fewer high address wires than the formal schedule suggests. Use truth tables over 153 valid high addresses to remove dependencies and retain only future controls. Spend recovered wires on low monomials to avoid streaming changes.

## Prediction

Expect at least two loaders below 280 CCX and total below 3600 at Q405. Reject any implementation failing symbolic XOR, phase or default verification.

## Method

At each high product, compare its prefix span to the remaining required controls and future product directions. Test if the new control demands can be met from a smaller live basis. Use phase correction with surviving pairs as in exp-201. If fixed-order pressure remains high, test encoding low monomials in high wires or rearranging output blocks. Keep exp-206 components when cheaper.

## Status

2026-12-23 preregistered.
