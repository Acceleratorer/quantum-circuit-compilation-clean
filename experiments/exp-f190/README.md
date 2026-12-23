---
id: exp-f190
title: Domain-aware affine replacement of inverse nonlinear gates
task: invsqrt
status: done
result: 1706 distinct CCX or CSWAP sites rejected. Six remaining sites unreachable.
date: 2026-12-23
---

## Hypothesis

Some carry products or controlled swaps may be representable by affine functions of other available wires on the legal input domain. Each such replacement avoids a Toffoli without changing width.

## Prediction

Expect at least one CCX or CSWAP replacement to survive 4096 sample points and at least one to fail on a larger sample. The promotion threshold is one expected Toffoli saved at Q36.

## Method

Extend exp-f189 to reduce the CCX product or controlled-swap toggle against all wires excluding the modified target or targets and including the constant. For a controlled swap also allow the invariant XOR of both targets. A failed fit on any valid subset rules out that site's branch-independent replacement. Compare independent branches and larger samples for survivors. Require a default full verifier PASS and cost improvement before promotion.

## Results and conclusion

The prediction failed. Zero of the 1,342 visited sites on the first trace fit an affine replacement. Across 713 traces, [1,706 sites](results.json) had a counterexample. The other six sit in the same unreachable block, lines 23264 through 23385. [Guard enumeration](guard.py) exhausts all 32 assignments to the five relevant HMR writes including the overwritten b88. The six sites already cost zero executed Toffolis. Keep the verified circuit.

The search tests sites independently on fixed measurement traces. A rejection means some valid input subset has no affine expression on that trace. This leaves joint substitutions and non-affine synthesis open. Reproduce with the exp-f188 KMB and Python 3.12 by running search.py followed by guard.py. The first three traces use exp-f189 inputs. Seeds 190 through 349 use 32,768 draws, then seeds 350 through 899 reuse exp-f189 inputs.

## Status

2026-12-23 closed after rejection. No substitution promoted.
