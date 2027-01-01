---
id: exp-427
title: Reversible p2 quotient and cleanup island
task: dqi
tests: ["768-row p2/off-branch simulator corpus"]
status: pass
date: 2027-01-01
commit: f0ff2a0
result: PASS_REVERSIBLE_P2_QUOTIENT_CLEANUP_Q78
---

# Exp-427 — reversible p2 quotient and cleanup island

## Preregistered question

Can the p2 BM-state formula be implemented as a reversible, selector-controlled
78-qubit island that maps all 648 checked p2 states to their Exp-406 pivot code,
clears the target branch's 30 added wires, and leaves all 120 other checked BM
states and their phase unchanged?

## Frozen semantics

- Corpus: `exp-407-bm-state-to-pivot-stage/checked_prefixes()`, with its final
  BM state packed by `state_register`: 768 rows, 648 p2 targets `(L, shift) =
  (2, 2)`, and 120 off-branch rows.
- On the target branch, let `r = B1`, `alpha = C1 XOR r`, and
  `q = C2 XOR alpha*r`. The pinned formula is
  `a = last/q`, `t = q XOR r^2`, and `u = alpha*q XOR r^3`; write
  `(a, r, t, u)` to the four 12-bit word registers and clear all 30 added
  bits. `q` must be nonzero on every target row.
- Off-branch rows must be exact identity over all 78 data bits. Phase flips
  must be zero on all 768 basis-state rows, and all borrowed work wires must
  be clean after each row.
- Use the existing reversible GF(2^12) arithmetic helpers for the quotient
  and products. A per-row lookup/table decoder does not satisfy this gate.
- Measure static paid Toffolis and total executed paid Toffolis divided by
  the same 768-row corpus. Report basis-state evidence only; do not claim
  selector-superposition or arbitrary-state correctness.

## Preregistered prediction

The arithmetic island should fit at Q=78 by borrowing only wires known to be
clean on the selected p2 subspace and using one globally clean HMR wire
serially. Prediction: all 648 targets and 120 off-branch identities pass,
with zero phase flips, static paid Toffolis below 25,000, and corpus-mean
dynamic paid Toffolis below 21,000 per row. If the selector-controlled
division cannot preserve off-branch data with the available clean HMR/work
schedule, stop and record the exact missing workspace or semantic invariant;
do not fall back to a corpus lookup.

For scale only, the current DQI-only tie gate under the exp-348 fixed-component
assumption is about 209.199B cost, or 216,804 mean Toffolis at Q=900 and
R=1.1912604648. Exp-427 is a branch island, not a full-DQI cost or score
claim.

## Verification plan

1. Confirm the 648 p2 denominators are nonzero and that the classical formula
   agrees with Exp-406 for each target.
2. Build the selector-controlled arithmetic and cleanup circuit at Q<=78.
3. Simulate all 768 packed BM states with a fixed seed; compare target output,
   off-branch identity, added-wire cleanup, phase, and borrowed-wire cleanup.
4. Save the KMB hash, static paid-Toffoli count, dynamic total, and per-row
   dynamic mean in `result.json`.

No Kaggle action, full DQI build, official verifier run, leaderboard score, or
submission is part of this experiment.

## Result

**PASS** on the preregistered 768-row basis-state corpus. All 648 p2 targets
match the Exp-406 pivot code, all 120 off-branch states are exact identity, all
30 target added wires and borrowed non-output workspace are clean, and the
simulator reports zero phase flips. The selector-superposition case remains
untested.

| Metric | Result |
| --- | ---: |
| Peak qubits | 78 |
| Peak borrowed work wires | 28 |
| Static paid Toffolis | 14,979 |
| Dynamic paid Toffolis, all 768 rows | 11,250,494 |
| Dynamic mean per row | 14,649.08 |
| KMB SHA-256 | `e2eda79a323302bd12b6d2033adf176afe2b9f1991b443577c1e24d00ba06454` |

The implementation uses the q-dependent reversible quotient and product
arithmetic, a serial HMR scratch wire, and dirty-wire decompositions for the
selector-controlled Toffoli operations. It contains no per-row lookup fallback.

## Reproduce

From the `tmp/github_publish` checkout, run:

```powershell
& '..\..\.venv\Scripts\python.exe' experiments\exp-427-p2-quotient-cleanup\p2_quotient_cleanup.py
```

This regenerates `result.json` and the KMB circuit. The KMB is ignored by the
repository's generated-artifact rule; its SHA-256 is recorded above and in the
receipt.
