# Exp-295: Canonical mixed-output basis

Canonicalizing the mixed-output basis leaves all three proxy counts unchanged: **269/264/229**, versus retained-parent **244/239/199**. No slot improves. This is another representation test inside the existing compiler architecture, not a new circuit family result.

The adapter clears other pivot positions in the compiler's echelon basis. Every basis-column XOR receives the inverse change in the output reconstruction map. Pivot ordering follows the compiler's low-degree filtration, so its basis levels remain valid. Exact uint32 reconstruction checks verify that the mixed tensor map is unchanged before decomposition. The upstream source stays unchanged; only the in-memory analysis wrapper is temporarily replaced.

The controls are the hash-checked original rebuilds from exp-294 with identical source table, compiler and settings. All three candidates pass exact replay in both directions, including phase and scratch, and Kickmix confirms gate counts and widths. `test_basis.py` independently verifies 30 synthesis maps and canonicalization idempotence. [Evidence](../../evals/2026-12-22-exp295/summary.json) records basis operations, circuit hashes and compiler logs. No full-family cost, native verification or submission is claimed.
