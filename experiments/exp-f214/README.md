---
id: exp-f214
title: DQI source option matrix audit
task: dqi
status: planned
date: 2026-12-23
---

## Hypothesis
The frozen DQI source exposes a small set of structural switches around tail scheduling, carry cutoff, norm payment, and terminal masking. A deterministic option audit can identify configurations worth an official build and prevent repeating rejected or duplicate variants.

## Prediction
The audit will confirm the exp-f212 frozen configuration as the only currently verified point. It will enumerate nearby configurations, but cannot claim a cost reduction without rebuilding the circuit and running the official verifier.

## Method
Parse the checked-in frozen entry and the source modules under `src/dqi/qv2_m4/kit/repo`. Extract the active flags and documented switch domains. Produce a JSON matrix of neighboring configurations with a required verification gate. Do not synthesize or submit a circuit from this audit.

## Results\n\nThe source parser found the active frozen configuration and neighboring switch families. No candidate was built or verified in this experiment.\n\n## Conclusion\n\nThe audit provides a clean starting matrix, but it does not produce a new DQI circuit or score. Exp-f212 remains the best verified local fallback.\n\n## Status\n- 2026-12-23 static matrix generated. No verifier-ready candidate.\n
