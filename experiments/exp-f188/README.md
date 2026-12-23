---
id: exp-f188
title: Refit complemented rotations on V11
task: invsqrt
status: done
commit: 933cfbe
result: PASS 200540928 shots. Q36 cost 59153.35844 and projected GM 33.83032818.
date: 2026-12-23
---

> **Benchmark only.** [Exp-f193](../../experiments/exp-f193/README.md) found that 14 public chemistry loaders pass sequential verification but disagree with the documented XOR on other target words. Keep these archives out of submission pending correction or clarification.

## Hypothesis

The [Kalidenaiarys V9 construction](https://www.kaggle.com/code/kalidenaiarys/vqcc-chemistry-refit-dqi-risk-audit) can improve V11. Complementing each rotation bit and negating its angle shifts phase by minus the sum of angles. Complementing T and appending S adds one eighth turn. The resulting constant may improve the worst absolute margin.

## Prediction

Expect minimum margin 2.42 to 2.44 trillionths of a turn, 33 rotations at Q36, verified cost below 59160 and projected GM above 33.829 with unchanged M15 and chemistry.

## Method

Use exp-f187 tagged V11 data. Solve the complemented model with coefficient matrix B minus one, independently of the notebook angle vector. Compile the optimal shifts on the pinned V11 binary. Run the official full default verifier and recheck the 18-member archive before promotion.

## Results and conclusion

All predictions held. The [full report](invsqrt.json) shows 200,540,928 shots, 36 qubits and 33 arbitrary rotations. The largest error relative to tolerance is 0.99873853 at x = 957. Synthesis epsilon rose by 12.52%, reducing cost by 28.29565 despite a small increase in observed mean Toffoli count. The [archive comparison](../../evals/2026-12-23-exp188.json) confirms that only invsqrt.kmb changed from exp-f183. The [projected GM](results.json) rose by 0.00539246.

The [fit](fit.json) records zero-based KMX line indices and shifts in trillionths of a turn. Four solver rounds gave a minimum modeled margin of 2.430535 trillionths of a turn. For reproducibility, use the [replay instructions](../../module/public-portfolio.md). To refit, run exp-f187/extract.py followed by build.py without --replay in a scratch checkout. Different solver versions may choose a different optimal vector.

Credit to [Wellkilo V11 and its upstream authors via Kozykappa](../exp-f183/README.md), Kalidenaiarys for the complemented construction, [Maoxin123 for M15](../exp-f182/README.md) and the [exp-f175 chemistry authors](../exp-f175/README.md). The public notebook was read as text. The V11 shifts were fitted locally.

## Status

2026-12-23 verified, replayed and packaged locally. No Kaggle submission.
