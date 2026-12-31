---
id: exp-357
title: Type-I normal-basis DQI multiplier screen
task: dqi
status: closed_no_go_no_sub42_candidate
date: 2026-12-31
result: A Type-I optimal normal basis exists for GF(2^12), but its 23 normal-basis complexity is not a 23-term total multiplication tensor or Toffoli count; no sub-42 multiplier candidate was derived.
---

# Exp-357 — Type-I normal-basis screen

## Finding

GF(2^12) has a Type-I optimal normal basis because 13 is prime and 2 has
order 12 modulo 13. The `2n−1 = 23` normal-basis complexity counts the
per-output multiplication-table terms. The cited normal-basis paper describes
the standard Massey–Omura implementation as computing all `n²` coordinate
partial products: 144 for n=12. Neither count is a total tensor rank or a
Toffoli count.

The best-known symmetric bilinear-complexity table gives
`μ₂^sym(12) ≤ 42`, matching the tracked tensor's 42 terms. The exact degree-12
tensor rank is not established by that upper bound. A change of basis alone
cannot improve tensor rank, since invertible input/output basis maps preserve
the rank of the multiplication tensor. No explicit sub-42 decomposition or
reversible multiplier cost was produced, so this lead does not beat the
tracked construction.

Sources: [Type-I normal-basis construction and per-output complexity](https://eprint.iacr.org/2014/687.pdf),
[Ballet et al., Table 2, best-known symmetric bounds](https://arxiv.org/pdf/1906.07456#page=39),
and [the tracked rank-42 arithmetic tensor](../../src/dqi/pro_q2_897/exp/arithmetic/field.py).

## Scope

This closes the basis-only and 23-as-total-Toffoli interpretations. It does
not prove that rank 42 is optimal or rule out a future explicit sub-42 tensor.
No generator build, official verifier, or Kaggle submission was run.

See the [structured receipt](../../evals/2026-12-31-exp357-normal-basis-screen.json).
