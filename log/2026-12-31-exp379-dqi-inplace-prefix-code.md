# 2026-12-31 — exp-379 DQI in-place prefix code

The reversible code `(S0,S1/S0)` for nonzero `S0`, otherwise `(0,S1)`, determines the complete two-symbol BM state while preserving a 24-bit in-place representation. `S2,S3` remain residual, and the inverse restores all four prefix words. The native check passes 64 deterministic pairs and all 16 GF(4) pairs with clean scratch and zero phase flips at Q=86 and 237 paid Toffolis.

Full four-symbol BM states had no collisions in an exhaustive 256-prefix GF(4) screen and 256 deterministic GF(2^12) prefixes, but this is not a full-field proof. A native 48-bit code for the complete four-symbol state remains open. See the [experiment](../experiments/exp-379-dqi-inplace-prefix-code/README.md) and [receipt](../evals/2026-12-31-exp379-dqi-inplace-prefix-code.json).
