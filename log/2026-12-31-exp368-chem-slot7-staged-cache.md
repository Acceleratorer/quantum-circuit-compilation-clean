# 2026-12-31 — exp-368 Chemistry slot 7 cache screen

Ran the focused high-function reuse check on slot 7 across all 1,219 legal addresses in both forward and reverse directions. Exact replay preserves the values, HMR phase corrections, address, and clean scratch. The 143 high-only CCX events are 143 distinct full-domain Boolean functions; none matches an already-live wire. The candidate therefore remains 239 static Toffolis at 128 qubits, with zero saved gates.

This exact-product memoization route cannot reach the Chemistry-only gate: it needs about 998 saved Toffolis across 15 slots, or 67 per slot on average. A new product basis or factorization remains a different, untested search. See the [experiment](../experiments/exp-368-chem-slot7-staged-cache/README.md), [receipt](../evals/2026-12-31-exp368-chem-slot7-staged-cache.json), and [runner](../experiments/exp-368-chem-slot7-staged-cache/staged_cache.py).
