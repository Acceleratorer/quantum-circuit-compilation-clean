# exp-173 · Adaptive cleanup of inverse normalization flags

## Hypothesis

The last measurement tree in Atakan Aldemir V6 may admit a cheaper schedule using retained flags as controls. Predict at least 0.125 fewer expected Toffolis per shot at width 36.

## Method

Inspect the incoming flag functions, enumerate reachable cases and compare cleanup signs and workspace for each measurement path. Screen the generated circuit with the official inverse verifier and record coverage. Keep upstream changes separate from our own.

## Status

2026-12-22 · Planned after inspecting the V6 gate sequence.
## Result

The first adaptive-cleanup rewrite failed the official verifier at x=9 with a half-turn phase error. The failure occurs before any full-cost comparison, so the predicted gain was rejected. The original V6 remains the valid circuit.

## Decision

closed_no_go_phase. The flag equations were not sufficient to preserve the measured-phase correction. No generated circuit or submission is retained.
