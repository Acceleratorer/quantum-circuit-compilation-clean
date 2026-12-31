---
id: exp-385
title: Slot 7 low-rank product-function screen
task: chemistry
status: closed_no_go_linear_sharing_of_current_products
date: 2026-12-31
result: All 143 high-only and all 239 total CCX product functions have full exact rank modulo affine inputs; current-product CNOT sharing cannot reduce the gate count.
---

# Exp-385 — Chemistry slot 7 affine basis screen

## Question

Can slot 7's high-only products be replaced by a smaller set of product functions and free CNOT combinations, or synthesized directly as one layer of products of affine input functions?

## Method

The runner pins the exp-258 input table and exp-279 slot archive by SHA-256, verifies the unchanged circuit with the exact replay checker, and symbolically propagates ANFs in 46 formal inputs: 11 selector bits and 35 incoming word bits. It records every CCX control product. The exp-296 classifier selects the high-only subset and each selected ANF is evaluated on all 2 × 1,219 replay rows.

For the rank test, constant and linear terms are factored out as free affine functions. The coefficient vectors of all remaining monomials are row-reduced over GF(2). The same rank is also computed on the actual 2 × 1,219 replay truth rows, so the result accounts for dependencies caused by the legal address and table domain. A second exact span check includes all pairwise products of the 46 affine input functions; any one-layer circuit with affine controls and CNOT recombination must lie in that span.

## Result

The parent passes exact forward/reverse replay at **239 static Toffolis and 128 qubits**. All **143 high-only products** are independent modulo affine functions on the legal replay domain (rank 143). The same holds for all **239 CCX products** (rank 239), so none can be replaced by a CNOT combination of the other existing CCX products. Only **12 of 143** high-only functions lie in the span of all pairwise products of affine input functions; a one-layer affine-product circuit cannot represent the other 131 even with arbitrary free CNOT recombination.

In the formal 46-input ANFs, 12 high-only functions have degree 2 and the remaining 131 have degree 4–8. The exact replay-domain span test confirms those 131 are outside the full one-layer affine-product space, so deeper multiplication or a different strategy is required. This closes low-rank linear sharing of the current product set and one-layer affine products. It does not rule out a redesigned cascade, a liveness-aware basis, phase synthesis, or a different state representation.

## Reproduce

```powershell
..\..\.venv\Scripts\python.exe experiments/exp-385-chem-slot7-affine-basis/slot7_affine_basis.py
```

The runner writes [`result.json`](result.json) and the [evaluation receipt](../../evals/2026-12-31-exp385-chem-slot7-affine-basis.json). No candidate circuit was emitted and no official verifier or submission was run.
