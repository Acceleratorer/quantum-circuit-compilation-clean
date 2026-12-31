---
id: exp-352
title: Shared-control CCX factoring census
task: dqi
tests: tests/test_exp352_ccx_factor.py
status: closed_no_go_zero_factorable_pairs
date: 2026-12-31
result: The tracked 897-qubit DQI build has zero safe shared-control CCX pairs, even across any number of fully disjoint gates; no score candidate was produced.
---

# exp-352 — shared-control CCX factoring census

## Question

Does the exact rewrite

```text
CCX(s, b, t); CCX(s, c, t)
    -> CX(c, b); CCX(s, b, t); CX(c, b)
```

remove Toffoli gates from the tracked source-generated DQI circuit? The rewrite
uses `s*b XOR s*c = s*(b XOR c)` and restores `b`; it preserves the unitary
when both Toffolis share one control and one target.

## Method

`src/dqi/generate.py` rebuilt the pinned `pro_q2_897` baseline. Its SHA-256
matched the generator's expected `b3354f60...` hash. Kickmix exported the exact
build as KMX, then [`scan_factor.py`](scan_factor.py) streamed the text without
loading the 55.8 million operations into Python objects.

The scan counts only pairs with the same target and exactly one shared control.
It allows any number of intervening gates when they touch none of the four
involved qubits. It stops at measurements, bit operations, unknown operations,
or condition-scope boundaries. Inline-conditioned CCX gates are excluded; the
tracked build contained none.

## Result

The tracked build has **430,459 CCX gates** and **zero** eligible pairs:

- Adjacent pairs: `0`
- Pairs within 16 operations: `0`
- Pairs across disjoint gates at any distance: `0`

The latest public V43 compiler notebook independently reported zero adjacent
and zero 16-operation-window matches among **310,764 DQI CCX gates**. Its
InvSqrt and Chemistry passes also changed zero members. This experiment did not
modify a submission archive.

Decision: **close this rewrite for these two DQI circuits**. See the structured
[receipt](../../evals/2026-12-31-exp352-ccx-factor.json) and
[run log](../../log/2026-12-31-exp352-ccx-factor.md).

## Reproduction

From the repo root, build and export the pinned source circuit:

```powershell
New-Item -ItemType Directory -Force -Path 'tmp/exp352' | Out-Null
& '..\..\.venv\Scripts\python.exe' -I -B 'src/dqi/generate.py' 'tmp\exp352\baseline.kmb'
& '..\..\.venv\Scripts\python.exe' -I -B -c "import kickmix as km; c=km.Circuit.from_file('tmp/exp352/baseline.kmb', format='kmb'); c.to_file('tmp/exp352/baseline.kmx', format='kmx')"
& '..\..\.venv\Scripts\python.exe' -I -B 'experiments/exp-352-ccx-factor/scan_factor.py' 'tmp/exp352/baseline.kmx'
& '..\..\.venv\Scripts\python.exe' -I -B 'tests/test_exp352_ccx_factor.py'
```

The KMB and KMX files are generated staging artifacts and are not checked in.
