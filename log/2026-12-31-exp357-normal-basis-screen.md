# 2026-12-31 — exp-357 Type-I normal-basis screen

GF(2^12) admits a Type-I optimal normal basis since 13 is prime and 2 has
order 12 modulo 13. The normal-basis complexity `2n−1 = 23` is per-output
multiplication-table complexity. The standard Massey–Omura construction
computes 144 coordinate partial products at n=12; the 23 figure is not the
total tensor rank or a Toffoli count.

Ballet et al.'s Table 2 gives the best-known symmetric bilinear upper bound
`μ₂^sym(12) ≤ 42`, matching the tracked tensor. No explicit sub-42 tensor or
reversible multiplier cost was derived, so the basis-only lead is closed. No
generator build, official verifier, or Kaggle submission was run.

Sources: [normal-basis multiplication paper](https://eprint.iacr.org/2014/687.pdf),
[Ballet et al., Table 2](https://arxiv.org/pdf/1906.07456#page=39),
and [tracked tensor source](../src/dqi/pro_q2_897/exp/arithmetic/field.py).

See the [experiment](../experiments/exp-357-normal-basis-screen/README.md)
and [structured receipt](../evals/2026-12-31-exp357-normal-basis-screen.json).
