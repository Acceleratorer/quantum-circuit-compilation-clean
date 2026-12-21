# Exp-267: Exact guarded phase audit for the current InvSqrt route

The eight interior CZ terms in zero-based `[30887,31363)` cannot all be moved
to the output boundary using only free Z/CZ gates on the 22 selected output
bits and seven unchanged flag wires while preserving each measurement guard.
The suffix `[31363,31438)` is unchanged. Other ancillary wires and alternative
computation schedules are outside this output-boundary representation test.

| Guard | Interior terms | Minimum phase degree, all128 flag profiles | Minimum degree, legal inputs |
|---|---:|---:|---:|
| b528 | 4 | 5 | 3 |
| b526 | 2 | 5 | 3 |
| b520 | 2 | 3 | 3 |

The audit propagates exact output-bit linear forms backwards through the
current routing gates, combines the phase terms separately for each guard,
and computes GF(2) algebraic normal forms. For legal classes it solves exact
binary coefficient systems, with an explicit degree-three representation.
No floating phase tolerance or probability model is used.
Degree statements use these output-bit and flag variables; they are not
global circuit lower bounds or minimum Toffoli-count claims.

The impossibility check also allows every data-data CZ, data-flag CZ,
flag-flag CZ, Z and even a free constant phase. For each guard the JSON stores
actual legal input witnesses: every one of these436 free features XORs to0
over that witness set, while the required phase XORs to1. This covers the
possibility of exploiting fixed leading bits within a magnitude class.

`tmp/exp267/phase_audit.json` contains the original eight instructions, exact
coefficient truth tables, full-profile algebraic normal forms, minimum-degree
legal-class fits and free-gate contradiction witnesses. It binds the current
KMB SHA through exp-265's independently verified KMB/KMX provenance and
requires the exact current KMX hash. Legal profiles come from exp-265's all-x
boundary audit for three specified measurement histories; this experiment
makes no broader measurement-history claim.

```
.venv/Scripts/python.exe tmp/github_publish/experiments/exp-267/phase_audit.py
.venv/Scripts/python.exe tmp/github_publish/experiments/exp-267/test_phase_audit.py
```

Tests compare the binary solver with brute force and independently replay
the original phases as scalar Boolean gates on all128 profiles and every
legal contradiction witness. No circuit is rewritten and no search runs.
