# 2027-01-01 — Exp-411 controlled HMR round trip

Exp-411 wraps a 12-bit streamed inverse and its reverse behind a quantum
selector. The rerun passes all 4,096 computational-basis values for both
selector states with the first successful 27-wire borrowed workspace, Q40,
3,334 static paid Toffolis, clean workspace, and zero phase flips.

The simulator cannot prepare selector superpositions. The report gives a
bounded per-record coherence argument for this wrapper structure, but does not
claim direct superposition verification or a successful full L1/L2 S2 update.

Evidence: [Exp-411 report](../experiments/exp-411-controlled-hmr-feasibility/README.md)
and [receipt](../experiments/exp-411-controlled-hmr-feasibility/result.json).
