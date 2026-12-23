---
id: exp-f173
title: Adaptive cleanup of inverse normalization flags
task: invsqrt
status: rejected
result: Half-turn phase error at x=9.
---

# exp-f173 · Adaptive cleanup of inverse normalization flags

## Hypothesis

The last measurement tree in Atakan Aldemir V6 may admit a cheaper schedule using retained flags as controls. Predict at least 0.125 fewer expected Toffolis per shot at width 36.

## Method

Inspect the incoming flag functions, enumerate reachable cases and compare cleanup signs and workspace for each measurement path. Screen the generated circuit with the official inverse verifier and record coverage. Keep upstream changes separate from our own.

## Status

2026-12-22 · Planned after inspecting the V6 gate sequence.
## Result

The first adaptive-cleanup rewrite failed the official verifier at x=9 with a half-turn phase error. The failure occurs before any full-cost comparison, so the predicted gain was rejected. The original V6 remains the valid circuit.

## Decision

closed_no_go_phase. The flag equations were not sufficient to preserve the measured-phase correction. The rejected output was available locally for diagnosis and was excluded from packaging.

## Follow-up

Write Fj for the predicate x < 4^j. On the b2310=0 path, measuring q28 and q29 adds signs for F2 XOR F4 XOR F8 and F3. The rewrite instead assigned the q29 outcome to F4 and also injected F5 on the q28 outcome. At x=9, F3 and F4 are both true, so their difference alone cannot explain that failure. The extra F5 sign can. Exp-f176 checks the incoming flags directly against the V6 prefix.
