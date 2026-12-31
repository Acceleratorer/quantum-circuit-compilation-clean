# 2026-12-31 — exp-359 M15 zero-guard audit

The active Q=897 generator routes its tail and cached-root inversions through
zero-aware helpers. Their flags control the action and correction paths and
are carried into phase-aware cleanup. A separate GF(2^24) division helper also
has an explicit zero-safe path.

The public M15 report concerns another 900-qubit compiled structure and does
not establish the same unflagged inverse call in this source. Close the direct
patch port. This was a static trace only; no source edit, build, test, official
verifier, or submission was run.

See the [experiment](../experiments/exp-359-m15-zero-guard-audit/README.md)
and [receipt](../evals/2026-12-31-exp359-m15-zero-guard-audit.json).
