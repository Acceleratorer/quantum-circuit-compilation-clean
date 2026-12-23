---
id: exp-f192
title: Reuse erased chemistry products under the 128-wire cap
task: dfthcsos
status: done
result: No dependent CCX products. Fourteen loaders have word-dependent controls.
date: 2026-12-23
---

## Hypothesis

An erased product can supply a later CCX toggle via XOR if the earlier value is retained between the gates. Exp-f191 only examined currently live values.

## Prediction

Expect at least one historical dependency in the 3220 products. A useful rewrite must save at least one CCX and fit the 128-qubit cap.

## Method

Represent every wire by its truth table over the 1219 addresses plus formal independent word variables. Reject nonlinear dependence on word registers. Reduce products against selection bits, the constant and all earlier products. For dependent products check peak occupied wires from the earliest contributing gate. Require phase-safe cleanup and official verification before promotion.

## Deviations

2026-12-23 formal affine propagation stopped when a CCX read a word-dependent control. Fourteen loaders have such controls. For rejection, test the two required traversals instead. A linear dependency valid on every input would also hold on these states.

## Results and conclusion

No matches. For every loader the rank increase over the initial address, word and constant vectors equals its CCX count. The 3,220 products are independent within their respective loaders even if every earlier product were kept. This rules out the proposed reuse. A word-dependent control by itself says nothing about whether the final XOR action is correct. Audit the actual output separately.

## Status

2026-12-23 complete. Run history.py after restoring the exp-f175 files.
