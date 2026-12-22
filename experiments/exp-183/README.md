---
id: exp-183
title: Verify V11 against the R24 inverse
task: invsqrt
status: planned
date: 2026-12-23
---

## Hypothesis

The V11 circuit in the Kozykappa notebook matches the Wellkilo digest and reduces verified inverse cost at fixed width.

## Prediction

Expect Q36, mean 1405–1406 Toffolis, 59180–59185 cost and at least 0.03 GM improvement over R24 at fixed DQI and chemistry.

## Method

Extract the XZ payload without executing notebook code. Require SHA-256 3366a5da95bb4a8001f0c694056252d2ff05eb66c43d5482131431588d046b0a. Run the bundled default verifier with all 200540928 shots and compare to exp-182. Reuse the same DQI and chemistry only with full receipts.

## Status

2026-12-23 preregistered.
