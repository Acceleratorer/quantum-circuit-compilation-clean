---
id: exp-f198
title: Use live mixed products as a conditional high basis
task: dfthcsos
status: done
result: 3824 CCX per pass, 32.83303378 local GM, phase and XOR checks passed.
date: 2026-12-23
---

## Hypothesis

At a fixed low address the mixed cache already spans all 76 valid high rows needed for each masked error. A controlled XOR using that basis saves the 25 newly generated high products per eligible circuit. Loader zero may be reusable unchanged if its arbitrary-target value and phase behavior can be independently established.

## Prediction

Expect 3900 CCX per pass or 3824 if loader zero is certified. Expect projected GM above 32.6.

## Method

At each affected low address solve for the correction in the span of live mixed functions. Use the exact low indicator as one CCX control. Require controls independent of target words. Certify XOR values symbolically for every target and address, and phase by tracking coefficients of all HMR outcomes. Verify default chemistry and assemble an archive only after the checks pass.

## Results and conclusion

The prediction held. The live basis supplies every correction on all ten masked loaders without another high cache. This saves 250 CCX per pass. Symbolic verification also permits retaining the public loader zero, saving 76 more. The other four circuits retain exp-f195. [Official chemistry](verifier.log) passed 78,016 shots at Q405, cost 267,036,605.11. [Local GM](results.json) improved from 31.98295 to 32.83303. No submission.

The [certificate checker](certify.py) represents every wire as an address truth table and 35 formal target coefficients. It rejects target dependence on nonlinear controls, measurements and phase operands. Each HMR introduces a fresh independent sign. Its coefficient must vanish before reuse of the outcome bit or termination. Every output must be the corresponding input XOR the intended delta, with selection restored and scratch zero. The [per-loader records](proofs.json) and [alternate probes](checks.json) supplement the verifier.

## Sources and reproduction

Use the [public portfolio restoration steps](../../module/public-portfolio.md). This derives from the Maoxin123 public circuits, including unchanged loader zero. The other components are the exp-f188 inverse, Maoxin123 M15 and Moran Zavdi factorization. See [exp-f197](../exp-f197/README.md) for how sign differences were replaced with address-only controls. Compiled assets stay local.

## Status

2026-12-23 complete. The four 320-CCX loaders remain the largest targets.
