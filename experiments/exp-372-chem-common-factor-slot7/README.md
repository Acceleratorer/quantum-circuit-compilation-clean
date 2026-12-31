---
id: exp-372
title: Slot-7 common-control product factoring gate
task: chemistry
status: closed_no_go_no_admissible_pairs
date: 2026-12-31
result: The exact a*b XOR a*c factoring pattern has no eligible CCX pair in slot 7's phase-free network.
---

# Exp-372 — Chemistry slot 7 common-factor test

## Question

Can the identity `a*b XOR a*c = a*(b XOR c)` replace two slot-7 Toffolis by one, using a CNOT conjugation around the remaining CCX, without changing any forward/reverse values, HMR phases, or scratch cleanup?

## Search class

The runner checks every pair of CCXs in each unconditioned `X`/`CX`/`CCX` segment. A pair qualifies only when both gates have the same target, share exactly one control, and every intervening gate is disjoint from the common control, both other controls, and the target. Phase and measurement operations split segments. This is the exact commuting scope where the algebraic factorization can be moved to the first gate without changing intermediate behavior.

## Result

No admissible pair exists. Slot 7 remains **239 static Toffolis / 128 qubits**, and the original emitted network passes exact full forward/reverse replay, including phase correction and clean scratch. The no-op candidate also passes the same replay. This factorization class saves 0 gates, far below the approximate 67-gate-per-slot average needed to scale toward the Chemistry-only score gate.

This closes only the common-control pair identity under the stated commuting conditions. It does not test broader affine bases, larger multi-gate Boolean resynthesis, or another product family.

## Reproduce

```powershell
& 'D:\Code\Kaggle\competitions\Google Quantum AI\.venv\Scripts\python.exe' `
  experiments\exp-372-chem-common-factor-slot7\common_factor.py
```

See [result.json](result.json) and the unique [eval receipt](../../evals/2026-12-31-exp372-chem-common-factor-slot7.json). The test uses the pinned exp-258 NPZ and exp-279 slot-7 KMB. No alternative KMB, full-family build, official verifier run, or submission was made.
