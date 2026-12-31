# 2026-12-31 — exp-365 DQI half-Bézout bridge feasibility

Read the pinned #246 and #247 source receipts. The data widths are compatible at 840 bits, but #246 supplies only a classical `S→(D,N)` test construction and an in-place `D,H` phase stage; there is no reversible syndrome prefix or global invalid-input extension.

The #246 stage reports 75,816.714 mean paid gates on 406 balanced diagnostics, not the official distribution. Under a symmetric two-pass budget, the missing prefix would need to stay below about 120,092 mean gates per direction to fit under 316,000, or about 70,655 per direction at the recorded fixed-component Top-1 gate. These figures are ceilings, not a feasibility result.

Next: prove and synthesize the in-place `(D,N)↔(D,H)` transform with a reversible invalid-domain fallback and at most 60 workspace qubits; measure exact cost before building the syndrome decoder. No circuit source changed and no submission was made. See the [experiment](../experiments/exp-365-dqi-halfbezout-bridge/README.md) and [receipt](../evals/2026-12-31-exp365-dqi-halfbezout-bridge.json).
