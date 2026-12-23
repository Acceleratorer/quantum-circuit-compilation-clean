---
id: exp-f197
title: Reconstruct address products and trade cache space for extra cross terms
task: dfthcsos
status: done
result: Full PASS at 4150 CCX per pass. Ten loaders below 280.
date: 2026-12-23
---

## Hypothesis

The public loader values depend on five known address monomials at the sign positions. Replacing them with clean address products restores full XOR behavior. If the enlarged cache exceeds 128 wires, omit infrequently used products and synthesize the remaining contributions separately.

## Prediction

Expect at least ten reconstructed loaders below 280 CCX, total below 4200. Require no alternate target discrepancies and a default verifier PASS.

## Method

Recover the scratch product dependencies and the output fanout by propagating linear forms through the pinned public KMX, substituting measured address functions for sign positions. Count use of each cached value across product gates, then schedule regeneration or algebraic corrections to fit 82 scratch wires. Reuse exp-f195 only where it costs less. Test all 1219 addresses, arbitrary word propagation, the independent alternate-target probes and official chemistry verification.

## Results and conclusion

The prediction held. The ten eligible loaders used 248 to 258 CCX each. The other five retained exp-f195. The [verifier](verifier.log) passed all 78,016 shots at cost 279,411,009.27. All 658,260 alternate word probes agreed.

The compiler replaces the sign differences by low-address monomials 3, 5, 6, 9 and 10. The last five cached functions are masked to one or two low-address values. Omit those five, release mixed products and generate a complete high-only basis to correct the residuals. This fits the 128-wire cap. Source dependencies were extracted from [Maoxin123 public loaders](../../module/public-portfolio.md) via exp-f175. The target-independent reconstruction and cleanup are new here.

## Status

2026-12-23 complete. Run build.py followed by the chemistry verifier on out/dfthcsos. Next test whether the unreleased mixed cache already spans every required correction at the selected low address.
