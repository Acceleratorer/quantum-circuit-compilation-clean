---
id: exp-349
title: Public chemistry table/factorization co-design gate
task: chemistry
status: closed_no_go_existing_public_combinations
date: 2026-12-31
result: None of 754 priced public PASS-tagged family records beats W82 or reaches the Top-1 chemistry cost gate; W82 also ties every selected loader slot's static-Toffoli minimum.
---

# Exp-349 — public chemistry co-design gate

## Question

Can an existing public chemistry word table combined with an existing
factorization family improve the W82/NPZ portfolio enough to matter for Top 1?

## Screen

The fresh public snapshot contains 88 word tables, 609 factorizations, and 755
family records. Of those, 754 records have public `PASS` status and priced
`Q`, `T`, and `lambda_eff` values covering all 88 tables. The screen ranked
those records by the recorded static `Q*T*lambda_eff` cost. It reused public
metrics and did not rerun the official chemistry verifier.

## Result

The current W82/NPZ family `6ddfe1f416c8` remains best:

- `Q = 405`, `T = 12,798`, `lambda_eff = 46.8620925517`
- cost `242,895,129.4933`
- seven family records share this same best combination

No priced PASS-tagged record beats the incumbent. None reaches the
equal-split chemistry gate of `201,303,923` or chemistry-only gate of
`166,834,426`. The separate 15-slot W82 audit finds the incumbent's 3,188
static-Toffoli sum equal to the sum of per-slot minima. The newest W82 family
`48e4531497b4` ties the incumbent's cost, lambda, T, and Q.

Decision: close public table/factorization recombination and W82 loader swaps.
Reopen only after a new word table or factorization shape has a static estimate
showing at least a 17.1% chemistry cost cut alongside a comparable Invsqrt cut.

## Receipt

See [`evals/2026-12-31-exp349-chem-co-design.json`](../../evals/2026-12-31-exp349-chem-co-design.json).
