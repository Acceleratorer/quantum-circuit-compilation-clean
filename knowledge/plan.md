---
id: plan
updated: 2026-12-02
direction: D-005
status: public_frontier_and_h195_linear_screen_closed_no_go
latest_audit: exp-123 closed compiled-only light-mu DQI lead at 306.425B
---

## Next experiment

There is no active full build. The latest live frontier is 35.08412; our
best completed submission is exp-109 at 33.40290 (team best approximately
33.40293), a 1.68122-point gap. Exp-120 refreshed the public frontier and
exp-121 audited the newest public optimizer; neither found a source-owned DQI
construction near the common-R gate.

The retained source-owned DQI baseline is Q≈890 with mean T≈359,300.734 and a
common-R bill of approximately 257.362B. A new candidate still needs roughly
57,861 mean-Toffoli reduction at Q<=900. The strongest complete public receipt
checked in exp-120 is a Q=900 DQI at 306.423B with one observed error, assembled
from known public components. Exp-122 tested the concrete H195 shortcut: the
source-owned 70-word initial map has exact rank 70 over GF(2^12), and removing
the last one or two output words lowers rank to 69 or 68. Directly dropping or
linearly reconstructing `u,v` is closed. Do not launch another private kernel
or submission until a source-owned DQI algorithm or transformation has an
explicit resource screen near 257.362B.

Exp-119 remains the bounded public DQI source scan; exp-120 is the frontier
refresh; exp-121 is the public optimizer audit; exp-122 is the H195 rank screen;
exp-123 verifies the newly published light-mu DQI member and closes it on the
score gate. All closed without a Top-1 build or submission. Compiled public
circuits remain provenance-excluded from source-owned work.

## Current gate (refreshed 2026-12-02)

- Live rank 1 is `35.08412`; exp-109 is our best completed submission at
  `33.40290`, with team best approximately `33.40293`.
- The fixed-component DQI common-R gate is approximately `257.362B`.
  Existing public DQI candidates around `305B` do not clear it.

## Closed recent directions

- Exp-120: no source-owned near-gate DQI build in the public frontier refresh.
- Exp-121: the prvsiyan optimizer assembles known components; local GM is
  33.35447 and no new circuit is generated.
- Exp-122: direct linear H195 `u,v` elimination is refuted by exact rank.
- Exp-123: compiled-only light-mu DQI hash `6f292c66...` passes at Q=900 and
  `306.425B`, about 19.06% above the source-owned common-R gate; no submission.
- Exp-110 paired ABI repair has only about 1,104T static credit, far below the
  required gate.

## Not pursued

- Public component assembly, chemistry-only refits, inverse-square-root-only
  changes, and static audits without a new DQI generator.
- Direct port of the published complete reversible BM circuit; it misses the
  eligible Q²T gate by a wide margin.
- D-005 remains closed; its proposed BM state could not be mapped to the pinned
  exp-063 generator.
