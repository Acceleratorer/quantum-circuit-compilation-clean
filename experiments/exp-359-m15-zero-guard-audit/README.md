---
id: exp-359
title: M15 zero-divisor risk against the pinned DQI source
task: dqi
status: closed_no_matching_unflagged_path_found
date: 2026-12-31
result: Static tracing found the active decoder uses explicit zero-aware inverse helpers and carries their flags through action, phase, and cleanup; the public M15 failure report does not directly identify a bug in this source.
---

# Exp-359 — M15 zero-divisor audit

## Public report

Discussion #772837 reports that some transformed 24-bit inputs in a public
M15-family decoder are zero before inversion, causing unflagged value errors.
The linked briefing estimates about 0.6 failures per 102,400-shot run and
38–46% clean runs in a 48-draw sweep. These are reported results for that
public circuit, not measurements of the tracked source.

## Pinned source trace

The active entrypoint in `src/dqi/generate.py` loads
`src/dqi/pro_q2_897/final_decoder/decode.py`.

- `final_decoder/decode.py` routes the tail inverse through
  `guarded.inverse_zero` and uses its zero flag to control the masked tail
  updates and correction. The flag is erased through `guarded.erase`.
- `final_decoder/conversion.py` routes the cached-root inverse through
  `old.inverse_zero`, uses its flag in the root action, then erases the
  zero-case product with `erase_product_zero`.
- Both guarded paths bind to `exp/inverse12_escape/zero1.py` through the
  cloned safe-scalar converter graph. The helper computes and returns a
  zero flag, and `inverse_apply_safe` conditions the action on it before
  phase-aware cleanup.
- `exp/arithmetic/division.py` separately provides `divide_zero`, which
  handles zero explicitly. Its cheaper `divide_preserving_factor` documents
  the narrower valid-subspace requirement `x=0` when `y=0`.

The reported public failure involves a different 900-qubit M15/M28/M15
compiled structure and a transformed GF(2^24) input. Sharing a field size or
using inversion does not establish that the same unflagged call path exists in
the pinned Q=897 decoder.

## Decision and limits

Close the direct M15 zero-safe patch port. The active source already exposes
zero and carries the flag through the inspected inverse/action/cleanup paths.
This static trace is not a full-circuit correctness proof and does not replace
the official verifier. No source was changed; no generator build, tests,
official verifier, or Kaggle submission was run.

See the [structured receipt](../../evals/2026-12-31-exp359-m15-zero-guard-audit.json)
and [run log](../../log/2026-12-31-exp359-m15-zero-guard-audit.md).
