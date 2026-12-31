# 2026-12-31 — exp-367 DQI two-symbol prefix

Re-ran the native two-symbol BM prefix prototype against 64 deterministic cases. The 40-bit state matches the classical reference, syndrome words restore, forward/inverse cleanup is clean, and no phase flips were observed. Synthesis uses 264 paid Toffolis at 911 qubits, 11 above the cap. This is a prefix component only; the full recurrence and decoder remain unbuilt. See the [experiment](../experiments/exp-367-dqi-prefix-prototype/README.md) and [receipt](../evals/2026-12-31-exp367-dqi-prefix-prototype.json).
