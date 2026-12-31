---
id: exp-351
title: Reduced-field Schur identity gate
task: dqi
tests: experiments/exp-351-schur-reduced-field/schur_gate.py
status: algebraic_identity_pass_no_resource_claim
date: 2026-12-31
result: Schur factorization passed 11,520 exhaustive GF(4) and 512 deterministic GF(8) cases; no reversible circuit or resource estimate was established.
---

# Reduced-field Schur identity gate

## Question

Can the exact Schur factorization already stated by the DQI source be checked
independently on small finite fields before considering any in-place circuit
mapping?

## Source equation

`src/dqi/qv2_m4/kit/repo/src/dqi_math/model.py`, in `bez_solve`, states

```text
Bez_n(A, B) = W diag(Bez_d(B, C), H_Q) W^T
A = Q B + C,  d = deg(B),  k = n - d
W = [e_0, ..., e_(d-1), B, xB, ..., x^(k-1)B]
H_Q[i,j] = Q_(i+j+1)
```

The prototype independently builds the Bezout matrices from the coefficient
definition in `model.py`, computes `Q,C`, constructs `W` and `H_Q`, then checks
the identity entry by entry. It does not call the production decoder or its
field helper.

## Gate and scope

- Exhaustive: every degree-3 `A` and degree-1/2 `B` over GF(4), with
  `x^2+x+1`.
- Deterministic sample: 512 degree-3 `A`, degree-1/2 `B` pairs over GF(8),
  with `x^3+x+1`.
- A failure is any differing matrix entry. The script stops at the first
  counterexample and prints the polynomials and matrices.

This gate checks the algebraic Schur identity only. Passing does not give an
in-place reversible implementation, a block-Lanczos construction, a gate or
qubit estimate, or an improvement to the competition decoder. The next gate
would need to specify the reversible workspace map for `W`, `W^T`, and the
Schur block solve, including singular/zero-pivot handling and uncomputation,
then prove that map independently.

## Run

```powershell
python experiments/exp-351-schur-reduced-field/schur_gate.py
```

The checked result is stored in `results.json`.
