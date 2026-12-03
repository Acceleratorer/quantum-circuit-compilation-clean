---
id: exp-147
title: Screen un-audited source-built DQI notebooks
task: dqi source screen
date: 2026-12-03
status: closed_no_go_resource_gate
---

# exp-147 — source-built DQI screen

## Evidence

The following public notebooks were pulled as source/metadata and read without downloading their large archives:

- `romakulichkin/dqi-reed-solomon-decoding-from-scratch`: classical NumPy decoder and educational cost context; no reversible circuit generator.
- `sheroleg/quantum-circuits-from-zero-2-the-dqi-decoder`: tutorial plus historical/public baselines; no new near-gate source circuit.
- `avazaku/probe-ranked-jacobi-889-qubit-dqi`, `avazaku/gauge-amplitude-cycle-888-qubit-dqi`, `avazaku/column-epigraph-889-qubit-dqi`, and `avazaku/epigraph-rank-scales-889-qubit-dqi`: chemistry optimization studies using upstream DQI members; no new DQI implementation.
- `dmitriigluzdov/quantum-circuit-compilation-from-source`: source assembly with a stated DQI resource point of approximately `Q=892`, `T=0.40M`, far above the current source-owned target of about `270,799` mean Toffolis at Q=890.
- `toshiaki517/qv2beat`: claims generator-source execution, but the terminal kernel failed before building because the expected generator input was absent (`AssertionError: kits == []`). No output or verifier receipt was produced.

## Decision

`CLOSED_NO_GO_RESOURCE_GATE`. None of these leads provides a source-owned DQI at or below the gate. No large archive was downloaded, no build was launched, and no submission was made.
