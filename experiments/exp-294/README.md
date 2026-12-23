# Exp-294: Actual-rank block partitioning in the Chemistry compiler

Using exact block row ranks in the partition score does not improve the three tested loader slots. Counts are **269/267/229**, versus **269/264/229** for the unmodified rebuild and **244/239/199** for the retained parent. The middle slot becomes three gates worse. These are compiler proxies, not complete-family costs.

The local adapter enumerates low-coordinate blocks of size at most four, separately within each phase-availability class. It computes each block's actual row rank and the default feature codimension, then uses a small exact partition DP to minimize that feature score. This replaces only the in-memory `make_blocks` callback; the pinned Apache-2.0 ThemBones source is unchanged and restored after each call. Seed zero, effort one, low_bits=4, brot=7, J=5 and auto engine match the control.

The optimized feature totals are 376/376/311. Those totals are not Toffoli counts: pairing, single features and engine choice still affect emitted cost. In particular, the middle slot's lower feature score produces more singles and a worse gate count. Do not promote this score as a runtime or synthesis improvement.

All six generated circuits pass exact forward/reverse replay on all 1,219 addresses, including measurement phases, address restoration and scratch. Kickmix independently confirms counts and widths <=128. `test_partition.py` checks ten partition optima by exhaustive enumeration and selected block ranks by independent dense elimination. [Evidence](../../evals/2026-12-22-exp294/summary.json) pins source/compiler/local planner hashes. No full family, native verifier run, archive or submission is produced.
