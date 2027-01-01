# 2027-01-01 — Exp-412 p3/p4 flag relocation

Exp-412 adds a Q78 adapter that moves intermediate pivot flags from
`added[24:27]` to Exp-406's `added[27:30]` decoder slots. Composed separately
after Exp-407 and Exp-408, it passes all 768 BM-state checks: p3 transforms
4/4 and keeps 764 off-branch identities; p4 transforms 2/2 and keeps 766.
Both have zero phase flips. Static paid Toffolis are 48 for p3 and 49 for p4.

Appending the Exp-406 decoder stays at Q78 and decodes all target states, but
breaks every off-branch identity and produces 386 off-branch phase flips for
each run. The next blocker is a branch-selective decoder that retains and then
cleans the selector. Exp-412 does not establish a complete BM decoder or
encoder.

Evidence: [Exp-412 report](../experiments/exp-412-p3-p4-flag-relocation/README.md)
and [receipt](../experiments/exp-412-p3-p4-flag-relocation/result.json).
