---
id: exp-197
title: Reconstruct address products and trade cache space for extra cross terms
task: dfthcsos
status: planned
date: 2026-12-23
---

## Hypothesis

The public loader values depend on five known address monomials at the sign positions. Replacing them with clean address products restores full XOR behavior. If the enlarged cache exceeds 128 wires, omit infrequently used products and synthesize the remaining contributions separately.

## Prediction

Expect at least ten reconstructed loaders below 280 CCX, total below 4200. Require no alternate target discrepancies and a default verifier PASS.

## Method

Recover the scratch product dependencies and the output fanout by propagating linear forms through the pinned public KMX, substituting measured address functions for sign positions. Count use of each cached value across product gates, then schedule regeneration or algebraic corrections to fit 82 scratch wires. Reuse exp-195 only where it costs less. Test all 1219 addresses, arbitrary word propagation, the independent alternate-target probes and official chemistry verification.

## Status

2026-12-23 preregistered.
