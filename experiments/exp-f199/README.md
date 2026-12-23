---
id: exp-f199
title: Recycle high address functions by reverse linear liveness
task: dfthcsos
status: done
date: 2026-12-23
---

## Hypothesis

The four 320-CCX loaders can use a 3/8 split if their high-address cache is rescheduled. Instead of retaining all intermediate high products, preserve the linear span of future operand demands across each cut. The low address needs four scratch wires, leaving 78 for high products.

## Prediction

Expect at least one schedule under 300 CCX per loader and a total below 3750. Reject if the cache cannot be realized within 128 wires or if the full XOR certificate fails.

## Method

Recover formal CCX operands from exp-f175 public loaders 1, 5, 7 and 11. Split address-only operands into high functions and low functions. Measure past/future rank intersections, including upcoming product creation. Recompute or reorder high products where necessary. Apply linear output contributions when the corresponding basis bit is first computed. Check cleanup, all target words and default verifier before promotion.

## Results and conclusion

All four original schedules and earliest-output variants peak at 81 high values. Even ignoring output demands, the high products need 80 in this formal model. The prediction failed for these orders. This does not rule out alternate factorizations or recomputation.

## Deviations

2026-12-23 stopped at the rank screen. No circuit to verify. Deferred general recomputation search.

## Status

2026-12-23 screen complete. Retain exp-f198.
