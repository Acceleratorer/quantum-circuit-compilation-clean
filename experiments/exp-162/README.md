---
id: exp-162
title: Late DQI source-tree screen and direct-Bezout sanity check
task: dqi
date: 2026-12-08
status: closed_no_go
---

# exp-162 - Late DQI source screen

## Decision

No submission. The newly checked public artifacts do not clear the retained
DQI gate, and the only locally reproducible source candidate is explicitly
`BUILT_UNVERIFIED`.

The retained portfolio remains the best known submission at `33.62521`.

## Gate

With inverse-sqrt and chemistry held fixed, the live rank-1 score requires a
DQI cost of about `259.226B` or lower. The retained DQI cost is
`305.026837B`, so a candidate needs roughly a 15% product reduction before a
Kaggle submission is worth spending.

## New public artifacts checked

| artifact | result |
|---|---|
| `b05204047elias/vqcc-dqi-889q-source-tree` | source README pins Q=889 and T=384,003 for `3c03fa53...`; this is the known Matt Liston/Syed v12 line |
| `manwithacat/vqcc-private-dqi-candidates` | README pins the same DQI `3c03fa53...`, Q=889, local score `317.508715B` |
| `codrin18/vqcc-private-circuits/dqi.kmb` | downloaded for provenance; SHA-256 `c8d6272154acbc1b40d546e5d3b69091f1bcefc7d494dda5a8a8b57da3d1fd14`; no verified cost evidence was published |
| `darkgobelin/qc-chem-kink` | all five chemistry checks PASS at `244,258,787.4325`, which is 102.7017 above the retained chemistry result; rejected |

The notebook titled `rishabhbafnaiiitd/quantum-circuit-compilation-rank-1-breakthrough`
was also audited. Its DQI archive has SHA-256
`4e9b50b1ee34b3eaf2b7f394873c2dd3dad4cddbdd1f12a348b4323b5eb41771`,
Q=892, mean T=`395,308.2494140625`, and verified DQI cost
`374,690,183,327.0319`. The audit found zero observed value/phase errors, but
the cost is far above the retained DQI and the title's rank-1 claim is not
supported by its own execution log. It is rejected.

## Local source measurements

The qv2 direct-Bezout source map passed 300/300 exact checks in both modes.
The triangular diagnostic used 10,500 unit products and 44,100 cross products
over 300 cases, so it is a correctness probe rather than a competitive
decoder. Evidence is in `evidence/`.

The expanded DQI source tree contains an `engineering64` candidate:

| Q | static T | status | expected T under its model |
|---:|---:|---|---:|
| 889 | 342,128 | `BUILT_UNVERIFIED_POST_C5_FIXED_CANDIDATE` | 340,823.1194 |

Its own report says it is not an integration or official verifier PASS and
requires external equivalence gates. At Q=889 this is above the roughly
319k-Toffoli frontier implied by the retained DQI cost, so it cannot approach
the 259.226B gate.

## Reopen condition

Reopen only when a source-owned decoder has a measured official cost below
`259.226B`, or when a complete public archive includes a verified component
below that gate. Do not submit this experiment.

