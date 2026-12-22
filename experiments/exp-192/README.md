---
id: exp-192
title: Reuse erased chemistry products under the 128-wire cap
task: dfthcsos
status: planned
date: 2026-12-23
---

## Hypothesis

An erased product can supply a later CCX toggle via XOR if the earlier value is retained between the gates. Exp-191 only examined currently live values.

## Prediction

Expect at least one historical dependency in the 3220 products. A useful rewrite must save at least one CCX and fit the 128-qubit cap.

## Method

Represent every wire by its truth table over the 1219 addresses plus formal independent word variables. Reject nonlinear dependence on word registers. Reduce products against selection bits, the constant and all earlier products. For dependent products check peak occupied wires from the earliest contributing gate. Require phase-safe cleanup and official verification before promotion.

## Status

2026-12-23 preregistered.
