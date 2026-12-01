# 2026-12-02 — exp-110 paired ABI screen

## Gate

The current D80 source baseline is `359,300.734` native mean T at `Q=890`.
The refreshed common-R tie gate is about `257.362B`, requiring roughly `57,861`
mean-T reduction from this line.

## Screen

`dqi_zn_pdl2.py`, `dqi_z2_pdr.py`, and `dqi_int_pdrfix.py` were hashed and
parsed with an AST resource ledger. The ABI table covers ordinary, single-gap,
and double-gap states in both directions, including quotient words, payload
heads, gap flags, source/gauge carriers, phase debts, normalization, scratch,
and restoration.

The source documents about `4 T` direct repair credit per block-direction for
two payloads. A generous eight-block, two-direction count is only `64 T`, or
`0.11%` of the required reduction. The source also says one adjacent
double-gap law is not repaired.

## Decision

Close full-build admission. The next admissible action is a small synthetic
n=8/7 probe. Require a measured five-digit reduction and complete forward,
reverse, ordinary, single-gap, double-gap, phase, and scratch checks before
spending a D80-sized build.

## Synthetic probe

The exhaustive 16-state selector probe passed the documented `B∧C` and
`(F,C2)` repairs. It intentionally exposes the remaining gap: at
`(B,C,F,C2)=(0,1,1,0)`, the current selector supplies only `s_(U-3)`, while
the source law requires `q0_(U-3)'·s_(U-3)+s_(U-4)`. This is recorded as an
unrepaired state, so the ABI is not promoted to a full-build candidate.
