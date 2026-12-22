---
id: exp-194
title: Rebuild target-independent chemistry loaders
task: dfthcsos
status: planned
date: 2026-12-23
---

## Hypothesis

A split address basis with all high and low monomials cached can reproduce the chemistry table without using sign bits as workspace. Low-degree structure in each output may permit rank compression.

## Prediction

Expect fewer than 6500 Toffolis per pass, Q405, identical words and no alternate-target errors. The strict baseline may score below exp-188.

## Method

Extract exp-175 forward words on all 1219 addresses and transform consecutive XOR deltas to algebraic normal form. Cache nonlinear high and low monomials within the cap. Factor the remaining terms over GF(2) and emit CCX with CX conjugations. Ensure arbitrary target bits never control a workspace operation. Check against original word tables, measurement cleanup and the exp-193 probes. Run the default official verifier before packaging with exp-188 inverse and M15.

## Status

2026-12-23 preregistered.
