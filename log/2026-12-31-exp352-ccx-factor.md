# 2026-12-31 — exp-352 shared-control CCX census

- Rebuilt `src/dqi/pro_q2_897` through `src/dqi/generate.py`; output hash matched the expected `b3354f60...`, with Q=897, 454,477 static Toffoli-like gates, 55,778,145 operations, and 430,459 CCX gates.
- Exported KMX and streamed 55,832,290 text lines. `scan_factor.py` found no adjacent, 16-operation-window, or any-distance safe shared-control CCX pair. All 430,459 CCX gates were unconditioned.
- The latest public V43 compiler run also reported zero factorable pairs in its 310,764-CCX DQI member, and no changed archive members across the tested portfolio components.
- Six targeted scanner assertions passed via `tests/test_exp352_ccx_factor.py`.
- No official verifier or Kaggle submission was run.

Receipts: [`exp-352`](../experiments/exp-352-ccx-factor/README.md),
[`structured census`](../evals/2026-12-31-exp352-ccx-factor.json).
