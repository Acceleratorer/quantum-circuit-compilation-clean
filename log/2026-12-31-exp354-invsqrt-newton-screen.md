# 2026-12-31 — exp-354 Invsqrt Newton screen

- A 64-bin linear seed has a relative error bound of `3.24e-5`; one Newton
  step reduces the ideal residual to at most about `1.58e-9`, under the
  verifier's tightest `2^-25` tolerance.
- At Q=36, the equal-split gate leaves about `1,106.55T` for arithmetic after
  33 phase rotations. The seed product and three Newton products have about
  `1,034` raw schoolbook partial products; just the `y0*y0` array carry cells
  add another `195T` under the optimistic one-Toffoli-per-cell charge.
- The screened subtotal is at least `1,229T`, exceeding budget by `122.45T`
  before QROM, normalization, rounding cleanup, phase logic, or workspace. This
  rejects the schoolbook implementation, not every multiplier design.

Receipt: [`exp-354`](../experiments/exp-354-invsqrt-newton-screen/README.md) and
[`structured evaluation`](../evals/2026-12-31-exp354-invsqrt-newton-screen.json).
