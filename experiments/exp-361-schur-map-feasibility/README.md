---
id: exp-361
title: Reversible Schur-map feasibility screen
task: dqi
status: closed_no_reversible_resource_case
date: 2026-12-31
result: The active decoder's Bézout solve is order 17 with two payloads, matching the classical model's Schur dimension; Exp-351 has no reversible W/H_Q map or resource evidence, so this lead does not pass the 217,126 mean-T gate.
---

# Exp-361 — reversible Schur-map feasibility

## Question

Does Exp-351's checked finite-field identity identify a distinct reversible
subroutine in the pinned Q=897 decoder, and is there enough evidence to carry
it forward as a candidate for the fixed-component DQI tie gate?

## Active dimensions

`final_decoder/decode.py` calls `convert_safe(b, A, B, monic_root=True)` and
later replays it in reverse with the phase token. The converter requires two
35-word arrays. It splits `B` into `E` (18 words) and `O` (17 words), then
`_bez_monic` reduces `E` and calls the cached-root solver with `O`, `E[:-1]`,
and two 17-word payloads. The recursive active routine is `old.look_solve`.
Thus the matrix order at the Schur solve is 17; Q=897 is the full circuit
width. The classical model independently calls `bez_solve(..., n=17)` for two
right-hand sides.

This establishes matching algebraic dimensions, not that the classical
factorization is already a reversible circuit. The active source uses a
phase-aware, zero-guarded lookahead Euclid path. Exp-351 verifies only
`Bez_n(A,B) = W diag(Bez_d(B,C), H_Q) W^T` on its recorded small-field cases.

## Gate and decision

The fixed-other-components score-equivalent gate is about **217,126 mean
Toffolis at Q=900**. Exp-360's public v16 manifest is a separate Q=900
artifact: it reports 29 fewer static Toffolis but a 305.012B default-salt
cost, 45.58% above the 209.510B DQI cost gate. That result does not price a
source-owned implementation of Exp-351's identity and is not a baseline
measurement for the pinned Q=897 source.

No reversible construction for generating and cleaning `Q`, `C`, `W`, or the
Schur block was found in the tracked code. No operation-level schedule prices
the two payload transforms, the `H_Q` solve, recursive work, inverse/pivot
branches, phase repayment, or full reverse replay. Since the pinned decoder
already has a recursive Bézout lookahead at this same dimension, the identity
alone gives no demonstrated cost reduction. **Close this feasibility screen
without a circuit port or submission.** This is a missing-evidence decision,
not a proof that every Schur-based circuit must fail.

Reopen with an explicit reversible map for the pinned 17-word layout, a proof
of singular and zero-pivot behavior, clean scratch and phase-correct inverse
replay, then a measured full-width mean-T result at or below the gate with
salt reliability checks.

No source was changed, no circuit was built, no official verifier was run,
and no Kaggle submission was made.

See the [structured receipt](../../evals/2026-12-31-exp361-schur-map-feasibility.json)
and [run log](../../log/2026-12-31-exp361-schur-map-feasibility.md).
