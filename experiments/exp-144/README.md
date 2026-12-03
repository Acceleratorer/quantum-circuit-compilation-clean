---
id: exp-144
title: Audit JinuSun slack-tightened chemistry refit
task: portfolio screen
date: 2026-12-03
status: closed_no_go_dqi_gate
---

# exp-144 — JinuSun terminal audit

## Evidence

- Kernel: `jinusun/vqcc-lb-33-62317-slack-tightened-chem-audit`.
- Kernel status reached `COMPLETE`; output was downloaded and hashed locally.
- Receipt SHA-256: `6e88f7c8ad648725bd4f78aca689f76d4fe72e7c18b1eb00d754a96b4e6d575c`.
- Output archive SHA-256: `4a83c6c0932ea46be5d815f2e2eddc1acd823de9eda09903ed456426003f1194`.
- All 18 archive members matched their pinned hashes and the official verifiers reported PASS.
- Invsqrt cost: `60,127.786384860774`.
- DQI cost: `306,423,123,329.58777`, Q=900, with one value error and zero phase errors.
- Chemistry cost: `244,309,440.86447397` for the shipped archive. The notebook's refit passed locally at `244,302,381.38889855`, a reduction of about `7,059.48` cost units.
- Default-salt local GM: `33.57154766126134`.

## Decision

`CLOSED_NO_GO_DQI_GATE`. The chemistry refit is valid but immaterial to the score target. The DQI remains about `19.92%` above the derived source-owned tie gate of `255,525,221,514.835`, and the candidate is a public compiled archive rather than a source-owned DQI build. Do not submit it.

The raw 144 MiB archive remains in local staging only; Git tracks the compact receipt and this decision, not generated circuit binaries.
