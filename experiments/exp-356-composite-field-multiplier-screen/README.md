---
id: exp-356
title: Composite-field GF(2^12) multiplier screen
task: dqi
status: closed_no_go_quadratic_karatsuba
date: 2026-12-31
result: The proposed GF((2^6)^2) Karatsuba construction uses 3×15=45 bilinear terms per product, above the tracked GF(2^12) tensor's 7×6=42 terms before basis conversion or cleanup.
---

# Exp-356 — composite-field multiplier screen

## Question

Could a direct quadratic composite-field representation lower the cost of the
tracked source-owned GF(2^12) multiplier enough to help reach the current
217,126 mean-Toffoli score-equivalent gate at Q=900?

## Static construction comparison

The tracked arithmetic tensor in
[`field.py`](../../src/dqi/pro_q2_897/exp/arithmetic/field.py) represents
GF(2^12) as a degree-four extension of GF(2^3). Its interpolation construction
uses seven evaluation products, each with the six-term GF(2^3) tensor:

```text
7 × rank(GF(2^3)) = 7 × 6 = 42 terms per GF(2^12) product
```

The proposed quadratic split GF((2^6)^2) uses Karatsuba's three GF(2^6)
products. With the tracked rank-15 GF(2^6) tensor, that is:

```text
3 × rank(GF(2^6)) = 3 × 15 = 45 terms per GF(2^12) product
```

The candidate is already three terms, or about 7.14%, more expensive per
product before basis conversion and cleanup. Its cost cannot improve the
tracked 42-term kernel, so this specific quadratic Karatsuba route is closed.

The exact dynamic multiplier-call count was not measured. It is unnecessary
for this per-call rejection. The tracked source build reference is
`b3354f60e459dcebe67910363e96498f8bb0aa7f699bc016ef962015c3732fd6`; its
Exp-352 census recorded Q=897 and 430,459 CCX gates. Those circuit totals are
context only and are not used as a per-call estimate here.

## Scope and limits

This is a construction-specific static screen. It does not prove rank 42 is
optimal, rule out a different sub-42 bilinear tensor, or establish the final
Toffoli count of a separately synthesized implementation. No new generator
build, official verifier run, or Kaggle submission was made.

See the [structured receipt](../../evals/2026-12-31-exp356-composite-field-multiplier-screen.json).
