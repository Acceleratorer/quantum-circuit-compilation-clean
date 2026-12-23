---
id: exp-f191
title: Two-pass chemistry loader affine simplification
task: dfthcsos
status: done
result: All 3220 individual chemistry CCX substitutions rejected on paired traversals.
date: 2026-12-23
---

## Hypothesis

The 1219 valid selection addresses and fixed angle words may let some CCX toggles be expressed as affine functions of other wires on both valid traversals.

## Prediction

Expect at least one removable gate in the 3220-gate loader family, unchanged Q405 and more than 0.001 projected GM gain if a substitution survives.

## Method

Use the pinned exp-f175 chemistry assets. Record forward and reverse inputs to each loader, requiring exact restoration. Simulate CCX toggles with bit slices on all 2438 cases and solve for a common affine expression excluding the target. Only allow deterministic value gates. Preserve every measurement and its phase correction. Check candidate words and run the official default verifier before any promotion.

## Results and conclusion

The prediction failed. No [individual product](results.json) had an affine expression in the remaining wires on both traversals. The test covered all 1,219 addresses in both directions at each of 15 loaders. All intermediate words were restored on the reverse pass. These traversals are a necessary subset of the full XOR-oracle contract, which requires arbitrary target words. Passing a screen would require further checks. No circuit changed.

Run `.venv/Scripts/python.exe -I experiments/exp-f191/search.py` after restoring exp-f175 chemistry.

## Status

2026-12-23 closed. Consider joint changes to the product basis.
