---
id: exp-104
title: Rebuild Diana v154 source portfolio
task: portfolio
status: running
date: 2026-11-30
result: Pending Kaggle Linux source build and official verifier measurement.
---

# exp-104 — Diana v154 source portfolio

This experiment rebuilds the three generator archives referenced by Diana's
public v154 submission notebook:

- `dziyanavalenta/q2026-v150-dqi-generator`
- `dziyanavalenta/q2026-v154-chemistry-generator`
- `dziyanavalenta/q2026-v154-isr-generator`

The kernel reads source archives and official competition inputs only. An audit
hook rejects reads of `.kmb` and `.kmx` files below `/kaggle/input`, so a
published compiled circuit cannot silently become a build input. Each archive's
own `build.py` checks its output manifest and hashes. The official invsqrt, DQI,
and dfthcsos verifiers then score the generated members and write a complete
`submission.zip` plus `receipt.json`.

The v150 DQI member is measured already in exp-100 at `341.530B`, so this run
is useful only if the v154 ISR and chemistry members are strong enough to move
the portfolio projection materially toward the live leader. No submission is
made from the kernel; submit only after reviewing the receipt and gate.
