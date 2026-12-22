# Exp-288: On-demand exact proposal selection

Both matched arms produce identical body hashes and direct error **159.78622112282148 mHa**. Over 20 accepted moves, adaptive selection uses 640 exact proposal columns versus 2,560 for the historical linear-128 selector. Wall time is **9.5146 seconds adaptive versus 9.3818 baseline**. The 75% reduction in exact columns does not establish a runtime improvement; this is one ordered comparison.

Both arms start from exp-286, freeze W and use seed 288. The callback queries batches of 32 until guarded curvature lower bounds certify the minimum among 1,024 sampled proposals, not the full angle lattice. The exp-282 callback defaults to None and preserves the historical path. Adaptive selection is not promoted to the default.

`test_adaptive.py` passes 100 random valid-bound cases, unique-query coverage, forced full coverage and early certificates. Exp-282/284 regressions also pass. [Evidence](../../evals/2026-12-22-exp288/summary.json) includes move histories, hashes, independent dense checks and timings. Both arms fail the 20 mHa gate; neither is compiled or submitted.
