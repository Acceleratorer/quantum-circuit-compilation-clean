---
id: exp-f208
title: Extend low encoding to both endpoint batches
task: dfthcsos
status: rejected
date: 2026-12-23
---

## Hypothesis

Solving the low encoding across the entire high schedule can remove the temporary eviction of three high products in the first batch. Direct output fanout and measurement cleanup may remove the final basis restoration.

## Prediction

Save at least 12 CCX from 3494 at Q405 and reach local GM above 33.38. Reject on any phase, full XOR, probe or verifier failure.

## Method

Include the first and final output groups in the exp-f207 linear constraints. Apply low-only output contributions during the first switch. Test a final measurement schedule that preserves the address and uses conditional quadratic phase corrections. Retain the cheaper schedule per loader and require default chemistry verification and portfolio hash checks.

## Results and conclusion

The endpoint expansion does not create a cheaper exact schedule. The first output groups still require all 89 independent high functions, while the final groups require restoration of the same high basis before measurement. Extending the low encoding to those endpoints therefore adds no removable switch or high-product operation. The middle-only exp-f207 schedule remains the cheaper verified construction. No build or verifier artifact was produced for this rejected hypothesis.

## Status

2026-12-23 rejected by structural cost screen.
