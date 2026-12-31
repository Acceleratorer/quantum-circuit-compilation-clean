# 2026-12-31 — exp-384 DQI four-symbol prefix transition

The in-place code `(S0,S1/S0,S2,S3)` round-trips 48 bits at **Q=86** and **237 Toffolis**. Its classical one-round BM transition from state-after-S2 plus S3 matches 256 exhaustive GF(4) prefixes and 64 deterministic GF(2^12) cases. The state transition has no native circuit; with the 840-qubit syndrome bank, the prefix codec alone projects to **878 qubits**. See the [experiment](../experiments/exp-384-dqi-prefix4-transition/README.md) and [receipt](../evals/2026-12-31-exp384-dqi-prefix4-transition.json).
