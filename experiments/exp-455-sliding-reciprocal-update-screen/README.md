---
id: exp-455
title: Sliding reciprocal update screen
task: dqi
tests: experiments/exp-455-sliding-reciprocal-update-screen/screen.py
status: negative_naive_update_cost
result: shifted-series identity passed, but direct update costs 299838T against an 82056T reserve
---

# Exp-455 · Sliding reciprocal update screen

**Decision: reject the direct coefficient-division update; keep faster algebraic sharing open.** The exact shift identity is real, but applying the ordinary unit-series division recurrence at every `m=2..34` costs 299,838 Toffoli-like gates before controlled updates, zero-pivot guards, normalization, or cleanup. That is 3.65 times Exp-449's 82,056.065T reserve.

## Identity

For one fixed `A` sequence with `A_m` and `A_(m+1)` nonzero, define `H_m[t]=A_(m+t)/A_m` and `F_m=1/H_m`. With `λ=A_m/A_(m+1)`,

```text
H_(m+1) = λ (H_m - 1) / x
F_(m+1) = F_m / (λ (1 + F_m) / x)
```

The denominator in the second line has constant term one. Its direct coefficient recurrence needs `m(m+1)/2` GF(4096) multiplications for an update from `m` to `m+1`. Across `m=2..34`, that is 7,139 field products. At Exp-449's 42T per field product, the subtotal is 299,838T. This rejects the direct recurrence only; a faster update with a separately proven resource model could still be screened.

## Checks and limits

The screen checks the identity on all 65,536 length-eight GF(4) coefficient sequences and on 5,705 valid adjacent shifts derived from the 224 length-70 GF(4096) fixtures used by Exp-442. It skips shifts with either normalized pivot zero. No identity mismatches occurred.

These are algebra checks, not a coherent BM circuit. They do not price a selector, zero-pivot handling, input-derived `A`, phase, or cleanup, and they do not validate every BM branch condition. No simulator or official verifier was run. The exact counts are in [result.json](result.json); rerun with `python experiments/exp-455-sliding-reciprocal-update-screen/screen.py`.
