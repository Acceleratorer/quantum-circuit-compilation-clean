---
id: plan
updated: 2026-12-02
direction: D-005
status: public_frontier_refresh_closed_no_go
latest_audit: exp-120 frontier refresh found no source-owned near-gate DQI build
---

## Next experiment

There is no active experiment. The latest live frontier is 35.08412; our
best completed submission is exp-109 at 33.40290 (team best approximately
33.40293), a 1.68122-point gap. Exp-120 refreshed the public frontier after
exp-119 and found no source-owned DQI construction near the common-R gate.

The retained source-owned DQI baseline is Q≈890 with mean T≈359,300.734 and a
common-R bill of approximately 257.362B. A new candidate still needs roughly
57,861 mean-Toffoli reduction at Q<=900. The strongest complete public receipt
checked in exp-120 is a Q=900 DQI at 306.423B with one observed error, assembled
from known public components. Do not launch another private kernel or
submission until a source-owned DQI algorithm or source-level transformation
has an explicit resource screen near 257.362B.

Exp-119 remains the bounded public DQI source scan; exp-120 is the follow-up
frontier refresh. Both closed without a build or submission. Compiled public
circuits remain provenance-excluded from source-owned work.

## Current gate (refreshed 2026-12-02)

- Live rank 1 is `35.08412`; exp-109 is our best completed submission at
  `33.40290`, with team best approximately `33.40293`.
- The fixed-component DQI common-R gate is approximately `257.362B`.
  Existing public DQI candidates around `305B` do not clear it.

## Not pursued

- Public component assembly, chemistry-only refits, inverse-square-root-only
  changes, and static audits without a new DQI generator.
- Direct port of the published complete reversible BM circuit; it misses the
  eligible Q²T gate by a wide margin.
- D-005 remains closed; its proposed BM state could not be mapped to the pinned
  exp-063 generator.
