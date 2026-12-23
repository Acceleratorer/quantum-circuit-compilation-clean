---
id: exp-f196
title: Three low bits and streamed high monomials for strict XOR
task: dfthcsos
status: done
result: No partition gain. Packaged full XOR chemistry with projected GM 31.98295.
date: 2026-12-23
---

## Hypothesis

Using three low address bits reduces per-output mixed rank to at most seven. Instead of holding all 144 high nonlinear monomials, split the high bits into two smaller groups and synthesize only the high functions needed, measuring them after use.

## Prediction

Expect fewer than 4200 CCX per pass if the cost of generating high-only functions can be shared. Require exact XOR action and official chemistry PASS.

## Method

Screen rank on a 3/8 split. Compare a streamed implementation with the existing 4/7 split. Also test alternate partitions and linear combinations of output columns. Retain the lowest verified strict chemistry build and package with exp-f188 inverse and M15.

## Deviations

2026-12-23 the 3/8 split requires 144 high nonlinear monomials. Compare a two-block stream, retaining all degree-two high products and computing higher products in two chunks, including correction terms from both chunks. Reject an over-budget schedule before circuit generation. Also screen all address partitions of size four.

## Results and conclusion

The prediction failed. The [stream estimate](screen.json) is 7,063 CCX even before charging cross-chunk dependencies. Of 330 four-bit partitions, 15 fit the 82-wire cache. None improved on exp-f195. Each pair of distinct nonzero mixed output columns in the original split has XOR rank 15. This rules out the tested pairwise basis changes only.

Retained [exp-f195 chemistry](../exp-f195/verifier.log) with the [refitted V11](../exp-f188/invsqrt.json) and [M15](../exp-f182/dqi.json). All 18 [members](manifest.json) matched their hashes. [Local GM](results.json) is 31.98295. Public inputs and inspiration are attributed in the component READMEs. No prize eligibility is asserted.

## Status

2026-12-23 packaged locally. See [reproduction](../../module/public-portfolio.md). No submission.
