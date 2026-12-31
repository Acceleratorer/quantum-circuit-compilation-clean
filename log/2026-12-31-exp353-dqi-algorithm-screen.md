# 2026-12-31 — exp-353 DQI algorithm resource screen

- The optimistic BM phase-only subtotal is 219,774T before its phase EEA; the
  EEA forward/reverse adds 88,940T, for 308,714T before BM reverse or workspace
  overhead. This is about 1.41× the current Q·T tie gate.
- Straightforward degree-35 PGZ elimination estimates to 15,470 variable
  GF(2¹²) products, or 649,740T for the locator solve alone at 42T/product.
- Both estimates miss the 217,126T mean-T gate at Q≈900. Neither estimate is a
  lower bound on every possible structured solver.
- No official verifier or Kaggle submission was run.

Receipts: [`exp-353`](../experiments/exp-353-dqi-algorithm-screen/README.md) and
[`structured evaluation`](../evals/2026-12-31-exp353-dqi-algorithm-screen.json).
