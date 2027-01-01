# 2027-01-01 — Exp-409 S2 composition audit

Exp-409 reran the Exp-403/405 S2 suffixes against one Exp-399 base on 768
deterministic prefixes (256 each for old L=0, 1, and 2). L0 remained identity
off branch. L1 and L2 did not: they mismatched 512/512 and 511/512 off-branch
cases and caused 122 and 133 off-branch phase flips. Unconditionally appending
all three suffixes mismatched all 768 states and caused 240 phase flips at
Q78/T1029.

The L1 divide's streamed inverse HMRs the `last` data register, and the current
Kickmix builder exposes no controlled-HMR method. The audit records the
conditional-cleanup blocker without claiming impossibility. No candidate was
submitted.

Evidence: [Exp-409 report](../experiments/exp-409-bm-s2-composition-audit/README.md)
and [receipt](../experiments/exp-409-bm-s2-composition-audit/result.json).
