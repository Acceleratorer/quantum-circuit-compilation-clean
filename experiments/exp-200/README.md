---
id: exp-200
title: Reduce correction rank with low indicator control changes
task: dfthcsos
status: planned
date: 2026-12-23
---

## Hypothesis

For the ten exp-198 masked loaders, adding a low indicator to either control of an output product changes only one slice. These changes can remove independent directions from the correction.

## Prediction

Expect at least 14 fewer CCX per pass than 3824 at Q405 and local GM above 32.85. Reject any change failing the phase, full XOR or official checks.

## Method

Use deterministic GF(2) elimination to find output parity constraints satisfiable by control changes while preserving the existing null space. Include free linear changes along the slice indicator and retained masked functions. Factor the remaining error as in exp-198. Reuse exp-198 checks and assembly. Run the isolated default chemistry verifier on any improved candidate.

## Status

2026-12-23 preregistered.
