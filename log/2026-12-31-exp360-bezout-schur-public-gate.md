# 2026-12-31 — exp-360 public Bezout-Schur gate

The local Apache manifest's LightningV08 v16 row reports Q=900, 29 fewer
static Toffolis (318,962 → 318,933), and a 305,012,153,052.13837 zero-failure
cost on its default salt. The local report file and notebook payload are not
available; the Kaggle pull returned 404. No code was copied.

The pinned source already uses a Bezout lookahead, but the manifest does not
show that its narrower-Schur changes transfer to the Q=897 source layout.
Even the reported public cost is 45.58% above the fixed-component tie gate,
and it has no multi-draw reliability evidence. Close the direct port.

See the [experiment](../experiments/exp-360-bezout-schur-public-gate/README.md)
and [receipt](../evals/2026-12-31-exp360-bezout-schur-public-gate.json).
