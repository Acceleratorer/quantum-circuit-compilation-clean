---
id: exp-f220
title: Public frontier audit after Areeb 33.88501
task: portfolio
status: audit_complete
date: 2026-12-23
---

## Findings

The public kernel scan found Areeb's `qai-hidden-costs-of-quantum-circuits-33-88501` as the strongest available artifact. Its archive changes only invsqrt and projects to `33.88500565`. Kaliden's `33.87811` archive is lower. Ramprasad's verifier-audited SOTA archive retains M15 but reports DQI cost `307.2138B`, so it is also lower and was not submitted.

No public artifact found in this scan exceeds the Areeb portfolio. Submission `60321813` remains the active score probe.

## Decisions

- Keep Areeb as the active candidate.
- Do not submit Kaliden or Ramprasad because both are projected below Areeb.
- Continue searching for a DQI reduction or chemistry reduction. The DQI catalog still has M15 as its best verified public cost.
