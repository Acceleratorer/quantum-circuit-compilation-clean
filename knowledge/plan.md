---
id: plan
updated: 2026-12-02
direction: D-005
status: public_dqi_source_scan_closed_no_gate
latest_audit: exp-119 public DQI source scan found no eligible near-gate build
---

## Next experiment

There is no active experiment.  The latest live frontier is 35.08412; our
best completed submission is exp-109 at 33.40290 (team best 33.40293), a
1.68122-point gap.  Exp-101's source-owned DQI screen remains closed at
Q=890, native mean 359,300.734, common-R bill 339.035B versus the current
257.362B gate.  The public leads checked on 2026-12-01 also stay above the
gate or reuse known frontier circuits.  Do not launch another Kaggle kernel
or submission until a new source-owned construction has a resource estimate
near the gate.

The exp-111 refresh closed the current public-lead route. Exp-118 then rejected the Q831 title lead: its notebook pins the already measured 3c03fa53 DQI and has no executed output or new source. Exp-119 then audited the newest public DQI/source candidates: the only complete new source build is far over width and cost, and the only near-width source variant saves 0.072%, far below the required reduction. The measured QV2
baseline is 317.509B; even zero observed errors at the same cost would be
313.736B, still 20.68% above the current DQI tie gate. Do not launch another
private kernel until a new algorithmic construction or source-level
transformation has an explicit resource screen that can plausibly clear the
roughly 18% reduction. Exp-069's 305.042B is only a measurement reference:
exp-056 rejects its dataset because its generators reconstruct released KMX
stages. Do not inspect, copy, or run its code or circuits. Do not open
parallel DQI branches.

Exp-091 also closed the cheap chemistry rank-99 matrix-pencil route: the
tracked V22 payload has 1,281 unique product terms across ten custom loaders,
and 128 seeded output-slice trials found no invertible slice for any loader.
This is not a tensor-rank lower bound; an explicit decomposition is required
before a chemistry kernel is justified.

Exp-097 closed the fixed joint GF(2^12) tensor lift. The seven-point GF(8)
lift expands to 49 joint terms, and projection through the existing tensor
gives only a 931-T best-case saving across the 31 best nonzero contexts. This
is far below the roughly 57,861-T DQI tie gate; the zero-context accounting is
also worse than baseline. No private kernel was launched.

Exp-098 closed the public ACC1 shared-denominator lead. QV2 already carries a
shared scale through its node extractor; the public 31,600-T figure is from an
incomplete different decoder and would still leave about 26,262 T above the
current DQI gate while adding 24 qubits. No private kernel was launched.

## Current gate (refreshed 2026-12-01)

- Live rank 1 is `35.04794`; exp-109 is our best completed submission at
  `33.40290`, with team best `33.40293` and a `1.64504` gap. See the
  [frontier refresh receipt](../evals/2026-12-01-frontier-refresh.json).
- The fixed-component DQI common-R gate is approximately `257.362B`.
  Existing public DQI candidates around `305B` do not clear it. No new
  submission or private build is justified by the current evidence.

## Historical gate

- Exp-089 rebuilt QV2 exactly and passed the official verifier, but its score
  is 22.19% above the refreshed tie gate. The S-001 substitution projection is
  `32.42186`, not a Kaggle score.
- Exp-069 measured `305.042B` with zero observed errors, but exp-056 rejects
  its dataset; it is not an eligible source or optimization base. Its
  `32.85767` S-001 substitution projection is measurement-only.
- The current live rank-1 gate is derived from the 2026-11-27 15:36 UTC
  leaderboard snapshot. A future candidate needs a credible resource screen
  before another private build, then official verification at three salts and
  a refreshed leaderboard before a submission proposal.
- Exp-090 audited the public QV2Beat and zero-test-cut leads; neither clears
  the source-owned gate. See
  [the audit receipt](../evals/2026-11-27-exp090-public-lead-audit.json).

## Not pursued

- Three non-best DQI generator profiles — higher reported cost than paired-plain; logged 2026-11-27.
- Direct port of the published complete reversible BM circuit — its width misses the limit; its `Q²T` cost is about 6.75x S-001's current conditional tie allowance (9.17x against the older exp-065 gate).
- D-005 remains closed: its proposed BM state could not be mapped to the pinned exp-063 generator; see the source-mapping receipt linked from the direction record.
