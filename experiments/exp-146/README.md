---
id: exp-146
title: Audit 48 dead invsqrt Toffolis
task: invsqrt screen
date: 2026-12-03
status: closed_no_go_score_gate
---

# exp-146 — 48 dead Toffolis audit

## Evidence

- Kernel: `kozykappa/vqcc-33-6234-frontier-48-dead-toffolis-audit`.
- The audit found 48 Toffoli-like operations in the public `19ac00a3` invsqrt that never execute across all inputs; no gate had a control that was always zero or equal, and no safe deletion was found.
- A separate commuting-CX redraw passed the official invsqrt verifier at `60,127.7627607106`, Q=36. Its SHA-256 is `648b715b4653b3cae35ce1f539d90c2bfd7a73f923fcfb3e2aab0013a522486d`.
- The measured rotation minimax saving is only `3.8538422302281106e-06` Toffoli-equivalent per shot.
- The DQI member is unchanged from the public frontier; this experiment provides no DQI improvement or source-owned generator.

## Decision

`CLOSED_NO_GO_SCORE_GATE`. The dead-Toffoli observation is useful for future compiler work, but the measured saving is negligible against the 1.54514-point gap to rank 1 and cannot change the Top-1 path. No submission was made.
