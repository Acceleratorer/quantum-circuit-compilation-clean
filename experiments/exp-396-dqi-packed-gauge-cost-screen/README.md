---
id: exp-396
title: Packed DQI schedule resource screen
task: dqi
status: reject_literal_packed_keep_gauge_followup_open
date: 2026-12-31
result: The literal #248 schedule prices at 17,153,220T under the local 42T/product screen; the #271 mul-add subset fits an optimistic envelope but leaves scale lowering and native width unresolved.
---

# Exp-396 — Packed DQI schedule resource screen

## Question

Does a concrete packed degree-17 schedule in this checkout plausibly beat the
score-equivalent DQI gate of 217,126 mean T at Q=900?

## Result

The local primitive receipt measures one clean GF(2^12) product at 42 paid
Toffolis ([Exp-392](../exp-392-dqi-state-encoder-resource-screen/README.md)).
The public [PR #248](https://github.com/corcondor/gvqcc/pull/248) reports
335,225 Frobenius products plus 73,185 ordinary products before quantum
controls. Translating those 408,410 word products at the local 42T primitive
price gives **17,153,220T**, about **79.0×** the entire DQI gate. This rejects
the literal schedule as a competitive lead. It is a resource screen, not a
formal lower bound or a native KMB count.

The newer [PR #271](https://github.com/corcondor/gvqcc/pull/271) reports a
word-level reduction from 4,178 to 1,516 nonlinear words for a unit-gap
degree-17 case. Its hybrid binary check reports 54,390 CCX per direction for
the lowered multiply-add subset, but leaves 153 inverse scales and 85 scales
per direction unlowered. PR #271 also reports a synthetic weighted D,N case
mean of 1,533 nonlinear words; this is not the donor's actual prefix data.

Exp-246's phase component reports 75,816.714 mean T on 406 balanced diagnostic
cases. Subtracting that from the 217,126T score-equivalent gate leaves
141,309.286T for both prefix directions. The reported #271 multiply-add
subset uses 108,780 CCX across forward and reverse, leaving an optimistic
32,529.286T for every omitted operation. These are mixed planning quantities,
not a measured composition: the #246 panel is not the official panel, and
#271 has no full native KMB or Q<=900 result. Its public note also says its
complete Python source was delivered separately, and this checkout contains
no packed-gauge implementation.

As a full-circuit reference, [PR #249](https://github.com/corcondor/gvqcc/pull/249)
reports Q=899 and 414,215.373 mean T. That complete native result misses even
the older 316K screen and does not provide a measured cost for #271's newer
word-level reduction.

## Decision

- Reject the literal #248 packed tape under the local primitive-cost screen.
- Keep #271 as a research lead, not a candidate. It is not possible to say it
  beats the gate until inverse-scale and scale operations, quantum controls, coherent
  history selection, physical workspace, the invalid-input extension, and
  D restoration are all lowered and measured together.
- Exp-394's native degree-one two-payload toy remains a correctness baseline;
  it does not establish degree-17 scaling.

No native full-DQI build, official verifier, Kaggle submission, or remote write
was made. The exact arithmetic is reproducible with:

```powershell
python experiments/exp-396-dqi-packed-gauge-cost-screen/resource_screen.py
```

The script writes [`result.json`](result.json). Public comparison points:

- [PR #248: packed variable-degree continued-fraction schedule](https://github.com/corcondor/gvqcc/pull/248)
- [PR #271: packed gauge Schur and Toeplitz reduction](https://github.com/corcondor/gvqcc/pull/271)
- [PR #249: full 899Q native reference, 414,215.373 mean T](https://github.com/corcondor/gvqcc/pull/249)
