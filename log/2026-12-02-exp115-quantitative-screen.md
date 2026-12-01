# 2026-12-02 — exp-115 quantitative screen

Screened H065, H139/H158, and H195 against the current source-owned DQI path.

- H065: generic 192T inverse has no runtime call site in the eligible final
  decoder. A deliberately wild 3,212T upper bound is only 5.55% of the 57,861T
  gate.
- H139/H158: the active scan is 44,275T. Even deleting the full scan leaves a
  13,586T deficit. The known 34-AND route is +19,961T.
- H195: no value contract, source-owned port, or cleanup schedule exists, so it
  cannot be priced or built responsibly.

No large build and no submission were launched.
