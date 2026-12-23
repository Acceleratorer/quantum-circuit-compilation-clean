# Exp-285: Frozen Chemistry proposal priorities

On exp-284, all three 128-query rankings recover the same best move among 1,024 sampled proposals: squared-error change -1.0605571826394303e-5 Ha². The exact norm term captures more negative proposals but provides no one-step objective gain at this budget. No move is applied.

The best proposal ranks 37th under the linear term, first under linear plus exact norm, and 15th under the curvature lower bound. A posthoc batch-16 simulation needs 32 lookups to certify the same sampled minimum. All exact values were already computed, so this is not a runtime benchmark. Exp-288 tests real on-demand selection.

[Evidence](../../evals/2026-12-22-exp285/summary.json) and [posthoc counts](../../evals/2026-12-22-exp285/adaptive_probe.json) pin source/target hashes and scope. `test_ranking.py` passes 120 independent dense perturbation-norm and curvature-enclosure checks. No fit, full metrics, compilation or score claim follows.
