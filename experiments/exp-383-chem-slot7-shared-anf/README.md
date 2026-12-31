---
id: exp-383
title: Direct shared ANF basis for Chemistry slot 7
task: chemistry
status: closed_no_go_direct_shared_monomial_basis
date: 2026-12-31
result: The 143 high-only products span 247 nonlinear monomials. Even the one-CCX-per-monomial compute/uncompute estimate raises the slot from 239 to 590 CCX and needs 247 dedicated live wires.
---

# Exp-383 — Chemistry slot 7 shared ANF basis

## Question

Can the 143 high-only CCX products in slot 7 be replaced by a shared cache of exact Boolean monomials derived from the 46 physical input bits?

## Method

The runner pins the exp-258 table and exp-279 slot archive by SHA-256, then symbolically propagates exact Boolean ANFs through slot 7. A monomial is represented by a 46-bit variable mask; multiplication uses Boolean idempotence (`x*x = x`) and coefficients reduce over GF(2). The exp-296 classifier selects high-only products over the complete 2 × 1,219 replay rows. Each selected ANF is evaluated against its full replay truth table, and the unchanged parent must pass the existing exact forward/reverse, phase, and scratch replay.

## Result

The parent passes exact replay at **239 static CCX and 128 qubits**. All **143** high-only products have distinct formal ANFs. They contain **16,072 total terms**, up to **146** terms per product, and span **247 distinct nonlinear monomials**. Those nonlinear monomials occur 15,798 times across the outputs.

Even an optimistic fully materialized basis with one CCX per nonlinear monomial costs 247 CCX to compute and 247 to uncompute. The other 96 parent Toffolis remain, for an estimated **590 static CCX**, **351 above** the parent. Keeping all 247 basis wires live would raise the slot from 128 to **375 qubits**, above the 128-qubit cap. This closes only the direct shared monomial-cache construction; it is not a lower bound on affine-product synthesis or a liveness-optimized circuit.

## Reproduce

```powershell
..\..\.venv\Scripts\python.exe experiments/exp-383-chem-slot7-shared-anf/slot7_anf.py
```

The runner writes [`result.json`](result.json) and the [evaluation receipt](../../evals/2026-12-31-exp383-chem-slot7-shared-anf.json). It reads the same pinned local table and archive as exp-368; no full Chemistry family, official verifier, or candidate submission was run.
