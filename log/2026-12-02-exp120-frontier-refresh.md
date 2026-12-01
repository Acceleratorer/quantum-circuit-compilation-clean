---
checked_utc: 2026-12-02
---

# exp-120 log — frontier refresh

Fresh leaderboard snapshot: rank 1 is 35.08412; our best is 33.40290 and the
team best is approximately 33.40293. The source-owned DQI gate remains about
257.362B at Q<=900, requiring roughly 57,861 mean-Toffoli reduction from the
retained Q≈890 baseline.

The post-exp-119 scan pulled newer DQI, chemistry, inverse-square-root, and
portfolio kernels. The strongest complete public receipt reports a Q=900 DQI
at 306.423B with one observed error and uses assembled public components. The
other near-frontier kernels either pin known DQI circuits, change chemistry or
invsqrt only, or provide static analysis without a new parametric DQI
constructor.

Decision: no private build and no submission. The next reopen condition is a
source-owned DQI construction with an explicit resource screen near the gate.
