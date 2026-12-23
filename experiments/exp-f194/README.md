---
id: exp-f194
title: Rebuild target-independent chemistry loaders
task: dfthcsos
status: done
result: All probes agree and default PASS. 6975 CCX per pass exceeds forecast.
date: 2026-12-23
---

## Hypothesis

A split address basis with all high and low monomials cached can reproduce the chemistry table without using sign bits as workspace. Low-degree structure in each output may permit rank compression.

## Prediction

Expect fewer than 6500 Toffolis per pass, Q405, identical words and no alternate-target errors. The strict baseline may score below exp-f188.

## Method

Extract exp-f175 forward words on all 1219 addresses and transform consecutive XOR deltas to algebraic normal form. Cache nonlinear high and low monomials within the cap. Factor the remaining terms over GF(2) and emit CCX with CX conjugations. Ensure arbitrary target bits never control a workspace operation. Check against original word tables, measurement cleanup and the exp-f193 probes. Run the default official verifier before packaging with exp-f188 inverse and M15.

## Results and conclusion

The [official verification](verifier.log) passed 78,016 shots at Q405 and cost 386,643,192.56. All 658,260 address/target probes agreed and the original words were preserved. The cost prediction failed. The [projection](results.json) is 29.02226. The 6,975 CCX per pass exceed the forecast because many low-address slices have full output rank.

Each product uses address-only controls. The target fan is conjugated by CX gates, so its effect is XOR independent of the starting word. Reverse-order HMR followed by conditional CZ cancels the sign of each cached product. The split address cache follows the design discussed in [exp-006](../exp-006/README.md). Source words and factorization come from [exp-f175](../exp-f175/README.md).

## Status

2026-12-23 complete. Run build.py then the official chemistry verifier on out/dfthcsos. Try a denser product basis before packaging.
