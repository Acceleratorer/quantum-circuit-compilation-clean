---
id: exp-201
title: Stream low controls through the original high cache
task: dfthcsos
status: planned
date: 2026-12-23
---

## Hypothesis

The four large loaders can preserve the original high scratch schedule by computing low controls only at use sites. Low function adjustments can also be deferred to separate passes when the cache is free.

## Prediction

Target under 300 CCX per affected loader and local GM above 33.0 with Q405 unchanged. Reject any implementation failing full XOR and phase checks.

## Method

Inspect Maoxin123 source schedules from exp-175. Measure actual wire availability and low control combinations. Try moving the low cubic product out of the high cache or replacing expensive low terms with a separately synthesized residual. Reuse exp-200 for other loaders. Require symbolic verification, alternate probes and default chemistry PASS before packaging.

## Status

2026-12-23 preregistered.
