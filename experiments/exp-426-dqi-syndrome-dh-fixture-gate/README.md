---
id: exp-426
title: DQI #246 syndrome-to-DH fixture and injectivity gate
task: dqi
tests: []
status: done
date: 2027-01-01
commit: b64b122
result: All 203 fixtures match the half-coordinate reference; the 200 unique syndrome vectors produce 200 distinct packed (D,H) values. No reversible KMB bridge is claimed.
---

# Exp-426 — syndrome-to-(D,H) fixture gate

## Question

Can the pinned #246 half-Bezout coordinate map be reproduced from the local
70-word syndrome fixtures, and is its packed `(D,H)` output injective across
the supported 0–35 error-weight corpus? This is the smallest useful gate before
attempting a reversible syndrome bridge.

## Frozen semantics

- PR #246 source: `f88814465d71ec05d9585efb78a7da1aca560e8d`.
- Field: polynomial-basis GF(2^12), modulus `0x1053`.
- Fixtures: the same 203 cases as #246 `verify_half.py`: four seeded random
  error vectors for each weight 0–35, 35 constant-numerator cases, and 24
  all-pole cases.
- Pack the 35 stored locator coefficients as `D[:-1]` (monic term omitted),
  followed by `H = [q0, T0..T16, U0..U16]`.

## Checks

1. Rebuild all 203 syndrome vectors and their canonical `(D,H)` outputs from
   the fixture definitions and BM/polynomial reference.
2. Compare the packed outputs against an independent application of the local
   Exp-365 `(D,N) <-> (D,H)` semantic map.
3. Count unique syndrome vectors and unique packed outputs; report any
   collision with fixture labels and weights.
4. Check the Exp-365 forward/inverse coordinate round trip on every supported
   fixture.
5. Generate seeded arbitrary 70-word syndrome vectors and record a concrete
   BM-degree-above-35 counterexample to the supported-domain restriction.

## Expected limits

This preregistration does not include a native bridge. Exp-365 has only a
classical `(D,N) <-> (D,H)` semantic prototype. Exp-367 has a native two-symbol
BM prefix but no full BM recurrence or `D,H` construction and exceeds the
900-qubit cap at Q=911. The full reversible `S <-> (D,H)` bridge, its clean
workspace schedule, and its paid-gate cost remain open.

No KMB, official verifier run, leaderboard score, or submission is planned in
this gate. If supported fixture outputs collide, stop and record the required
disambiguating state before considering native synthesis.

## Result

`fixture_gate.py` reproduces all 203 fixtures (144 random, 35
constant-numerator, and 24 all-pole). Its BM recurrence agrees with the local
Exp-045 BM state model; all 203 padded locator/frame results match the
independent Exp-365 `(D,N) <-> (D,H)` semantics; Exp-365's forward/inverse
mapping round-trips all 35 numerator coefficients on every fixture.
The fixtures contain three duplicate zero-weight syndromes, leaving 200 unique
syndromes and 200 distinct packed outputs, with zero collisions.

The concrete out-of-domain counterexample `S0..S68=0, S69=1` has BM linear
complexity 70. PR #246's degree-35 classical reference does not define its
`(D,H)` output. This gate establishes no circuit `F;F†` round trip or scratch
cleanup; the missing reversible 70-symbol BM-to-`(D,H)` circuit remains the
blocker. Exp-367's only native prefix is two symbols at Q=911, above the 900Q
cap.

## Status

- 2027-01-01 06:18:19 UTC: fixture checker and finite classical injectivity gate done; the reversible syndrome-to-(D,H) bridge remains unbuilt. Next: price a reversible bridge within the 60-ancilla allowance and Q≤900.

## Reproduce

Run from the `tmp/github_publish` worktree:

```powershell
& '..\..\.venv\Scripts\python.exe' experiments\exp-426-dqi-syndrome-dh-fixture-gate\fixture_gate.py
```
