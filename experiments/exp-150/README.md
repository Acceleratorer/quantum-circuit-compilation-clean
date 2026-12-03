---
id: exp-150
title: Source-only screen of ACC1 and four recent public candidates
task: portfolio
date: 2026-12-03
status: closed_no_go_source_screen
---

# exp-150 — source-only screen of ACC1 and four recent public candidates

## Scope

Screened five public notebook pulls before any long build or submission:

- ACC1 shared denominator DQI design.
- Toshiaki DQI motif scan.
- “When fewer qubits cost less” assembly/tutorial.
- Agentic Avengers “rank-1 breakthrough” notebook.
- “Quantum circuit compilation from source” portfolio assembly.

## Findings

### ACC1

ACC1 is a real DQI design note with a host-model round trip and a 24-qubit shared denominator. It claims about 31,600 Toffolis saved per shot, but it explicitly does not contain a complete `dqi.kmb` or a complete decoder build. It therefore cannot be submitted or priced as a portfolio component from this source alone. Its claimed 3% local DQI reduction is also insufficiently quantified against the current source-owned gate until a complete verifier run exists.

### Candidate 1

The motif-scan notebook is diagnostic. It exports/inspects existing DQI text and does not provide a complete source-owned circuit or a measured portfolio.

### Candidate 2

This is an explanatory assembly using already-public circuits. It reports 33.32790 on an older submission and explicitly reuses public inverse-square-root, DQI, and chemistry artifacts. It is not a new source-owned lead near the current 35.26648 rank-1 score.

### Candidate 3

The “rank-1 breakthrough” claims a hypothetical destructive CF decoder and rank truncation, but the notebook's concrete archive discovery path resolves public artifacts and its headline result is an old 25.15083 baseline. No complete source-owned implementation or verifier evidence for the claimed architecture was found.

### Candidate 4

The source compilation notebook is a reproducible assembly of the Syed Asad Ali portfolio. It reports the known public components (62-qubit inverse square root, 892-qubit DQI, 427-qubit chemistry) and no new source-owned improvement.

## Decision

No candidate cleared all four gates: genuinely new algorithm, source ownership, complete forward/reverse/phase/cleanup contract, and measured cost plausibly at or below the current DQI gate of 266,619.83 mean Toffolis at Q=890. No long build and no Kaggle submission were made.

The next productive move is to wait for a quantified complete source lead or work directly on a bounded ACC1 implementation with explicit verifier instrumentation. Blind submission is not justified.
