# 2026-12-31 — exp-356 composite-field multiplier screen

Static source review compared the tracked GF(2^12) tensor with the proposed
quadratic Karatsuba construction. The tracked tensor uses seven GF(2^3)
products at rank six each (42 terms). The proposed GF((2^6)^2) construction
uses three GF(2^6) products at rank 15 each (45 terms), before basis conversion
or cleanup. This route is therefore more expensive per product and cannot
improve the current 42-term kernel.

The source build reference is `b3354f60e459dcebe67910363e96498f8bb0aa7f699bc016ef962015c3732fd6`.
The exact dynamic multiplier-call count was not measured because it does not
affect this per-call rejection. No new build, official verifier, or Kaggle
submission was run. This closes only this quadratic construction; it does not
rule out a different sub-42 tensor.

See the [experiment](../experiments/exp-356-composite-field-multiplier-screen/README.md)
and [structured receipt](../evals/2026-12-31-exp356-composite-field-multiplier-screen.json).
