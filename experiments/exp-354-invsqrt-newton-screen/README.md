---
id: exp-354
title: Low-precision seed plus Newton Invsqrt gate
task: invsqrt
status: closed_no_go_schoolbook_newton
date: 2026-12-31
result: A 64-bin linear seed plus one Newton correction is numerically accurate enough; the screened schoolbook implementation reaches at least 1,229T before QROM/normalization/rounding cleanup or workspace, above the 1,106.55 arithmetic budget.
---

# Exp-354 — low-precision seed plus Newton gate

## Question

Can a small piecewise-linear seed followed by one inverse-square-root Newton
step beat the current V4 Invsqrt cost by the approximately 17.1% needed for the
equal-split Top-1 gate?

## Precision screen

Normalize `u` to `[1,2)` and use 64 equal-width seed intervals for
`f(u)=1/sqrt(u)`. The linear interpolation bound gives a relative seed error
below `3.24e-5`. One update,

```text
y1 = y0 * (3 - u*y0*y0) / 2
```

has residual `-1.5*e0^2 - 0.5*e0^3`, bounded by about `1.58e-9`, below the
verifier's tightest `2^-25` unrounded relative tolerance. Fixed-point rounding
still needs about 28–29 fractional bits across the intermediate products.

## Resource screen

The V4 baseline uses Q=36, 1,384.57 mean Toffolis, and 239.05 T-equivalent
rotations for cost `58,450.38`. The equal-split gate at the same width permits
at most 1,345.60 total T-equivalent operations. After the 33 rotations, the
arithmetic budget is about 1,106.55 Toffolis.

At the screened widths, the seed product and three Newton products have about
1,034 raw schoolbook partial products. A standard 15×15 array for `y0*y0`
also has 195 carry-compression cells. Charging just one Toffoli-like gate per
cell gives at least 1,229T, 122.45T above the arithmetic budget before QROM,
normalization, rounding cleanup, phase logic, or workspace. This is a
construction-specific screen, not a measured compiled circuit or a universal
lower bound.

Decision: no-go for submission under the screened schoolbook implementation.
Reopen only with a complete costed design below 1,106.55T while keeping Q at
or below 36, then verify the exact domain.

See the [structured receipt](../../evals/2026-12-31-exp354-invsqrt-newton-screen.json).
