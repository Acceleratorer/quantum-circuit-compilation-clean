# 2026-12-31 — exp-361 reversible Schur-map feasibility

The active Q=897 decoder accepts 35-word converter inputs, then reduces the
Bézout solve to order 17 with two payloads. The classical reference model uses
the same order and right-hand-side count, but it is not a reversible
implementation. The active circuit already has a phase-aware, zero-guarded
recursive lookahead Euclid path.

Exp-351's small-field identity checks do not specify reversible Q/C/W
construction, Schur solve, pivot behavior, or cleanup. No mapped operation
count or measured resource delta exists, so this lead does not clear the
217,126 mean-T fixed-component gate. Close the feasibility screen pending an
actual reversible map; this is not a proof that all Schur circuits fail.

No source change, circuit build, official verifier run, or Kaggle submission
was made. See the [experiment](../experiments/exp-361-schur-map-feasibility/README.md)
and [receipt](../evals/2026-12-31-exp361-schur-map-feasibility.json).
