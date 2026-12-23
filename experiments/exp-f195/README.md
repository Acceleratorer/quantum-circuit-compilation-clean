---
id: exp-f195
title: Recover a separable product basis for full XOR chemistry
task: dfthcsos
status: done
result: Paired products verified at 4400 CCX per pass, Q405.
date: 2026-12-23
---

## Hypothesis

The old loaders may contain a useful product decomposition even though their output depends on the initial target. Evaluate controls on the required forward state and test whether the observed functions can be regenerated using only address-derived monomials.

## Prediction

Expect at least 10 of 15 loaders to admit the split low/high address representation with under 250 CCX each. Target fewer than 4000 CCX per pass.

## Method

Track controls and outputs on all addresses. For each output-directed CCX, check if its controls admit sums of high-only and low-only functions in the 4/7 split. Recover the linear fan-out of each nonlinear product. Synthesize the delta as an independent XOR using address-based cached monomials and direct Clifford corrections. Fall back to exp-f194 if necessary. Test alternate inputs and require the official full chemistry verifier.

## Deviations

2026-12-23 initial inspection found that most source controls mix low and high addresses. Record the separation test and synthesize an independent paired-product decomposition from each delta instead of depending on the original fan-out. Pairing two terms for the same target produces high-only and low-only errors. Correct both by linear combinations of cached monomials. Reference the full-XOR design discussed in exp-006.

## Results and conclusion

The forecast failed. The 4/7 split did not separate both controls of all output products in any loader. Instead, independently factor the mixed coefficient matrix per output. For two cross terms AB and CD, apply (A+D)(B+C) and compensate AC and BD using same-side cached monomials. Uncompute controls before the next term. This yields 126 wires and 280 or 320 CCX per circuit, 4,400 per pass. All alternate inputs agreed. [Default PASS](verifier.log) at 288,900,583.01, a 25.28% chemistry cost reduction from exp-f194.

## Status

2026-12-23 complete. Run build.py then the official chemistry verifier on out/dfthcsos. Test whether changing the output basis reduces the sum of ranks.
