---
id: exp-122
title: Exact rank screen for H195 rational-place word elimination
task: dqi
date: 2026-12-02
status: closed_no_go_direct_linear_elimination
tests: tests/test_exp122_h195_rank.py
---

# exp-122 — H195 rank screen

H195 proposed that the final two field words `u,v` in `tail_inplace` might be
special rational-place values that could be omitted or reconstructed cheaply.
Before attempting a circuit edit, this screen checks the source-owned QV2
initial map exactly over GF(2^12).

## Result

The source map is a `70 x 70` matrix over GF(2^12) and has exact rank `70`.
Removing the last output word leaves rank `69`; removing both leaves rank
`68`. Thus each of `u` and `v` contributes an independent field word to the
source-owned payload map. No direct linear identity can eliminate either word
from the 70-word input contract.

This does not prove that every nonlinear tail transformation is optimal. It
closes the specific H195 shortcut of dropping or linearly deriving `u,v` from
the other 68 words. A new nonlinear value/cleanup construction would still
need a reversible map, width ledger, phase cleanup, and a resource estimate
near the `57,861T` DQI gate before a full build.

## Decision

`CLOSED_NO_GO_DIRECT_LINEAR_ELIMINATION`. Keep the current source baseline;
do not modify `tail_inplace` or launch a private kernel from this rank result.
