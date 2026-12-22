---
id: exp-187
title: Maximize V11 phase synthesis margin with fixed gate topology
task: invsqrt
status: planned
date: 2026-12-23
---

## Hypothesis

The V11 rotation angles may admit a larger minimum absolute margin or elimination of a tiny rotation after joint optimization. Either would reduce the synthesis cost.

## Prediction

Expect the 33-rotation margin to improve by less than 5 percent over V11 and removal of the smallest rotation to be infeasible. Promote only a verified lower cost at Q36.

## Method

Instrument all 36 Z_POW sites with distinct binary phase weights. Extract their activation bits and the residual sign from kickmix on every valid input. Cross-check original phase reconstruction on a separate sample. Compute official targets and tolerances. Use a cutting-plane linear program in units of 1e-12 turns to maximize the minimum absolute slack on the current phase branch, fixing Clifford and T angles. Screen removal of small rotations and recheck residuals against all inputs. Require the uninstrumented default verifier before promotion.

## Status

2026-12-23 preregistered.
