---
id: exp-f225
title: Submit Kaliden lower-cost inverse with verified M15 and chemistry
status: complete
task: portfolio
date: 2026-12-23
---

## Evidence

Candidate `kalidenaiarys/vqcc-33-88501-529-phase-blocks-to-529-cz-gates` has a fully verified inverse cost of `58867.65110560037`, slightly lower than Areeb `58867.68348745412`. The DQI hash is identical to M15 and chemistry cost is `244109794.93688515`.

The original published comparison projection `33.884936018403636` is inconsistent with the active portfolio calibration. Recomputing with the same constant as exp-f219 gives `33.885011877932975`, above exp-f219 `33.88500565349421`.

- archive SHA-256 `11d093f01ce9d0bb691c795db5605b8162398509986228b3eeecdd763f3f019c`
- inverse hash `620826329e008b34f7575aba8609e3729c090c55c1bcde369a64f92026bf0d7b`
- DQI hash `a245d193675198e073675895a0bff2b2877d027625ad53ed8438a9f6113d5cb1`
- Kaggle ref `60324981`

Kaggle completed submission 60324981 at **33.88501**, tied with exp-f219 and exp-f221 at public precision. No private score was returned.

> [Exp-f226](../exp-f226/README.md) confirmed that 14 loaders have arbitrary-word XOR counterexamples. Retain as a benchmark pending clarification.
