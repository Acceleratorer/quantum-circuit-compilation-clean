---
id: exp-117
title: Audit latest public 33.40543 and verifier-guided kernels
task: portfolio
date: 2026-12-02
status: closed_no_go_public_artifacts
---

# exp-117 — Latest public kernel audit

This bounded audit checked the two newest relevant public kernels after
exp-116. It did not execute a public notebook, copy a compiled circuit into a
source-owned build, launch a private kernel, or submit a candidate.

## Findings

### `areebbb/qai-trim-the-loader-33-40543-pending`

The notebook metadata attaches public datasets and prior kernels. Its own text
states that all 15 chemistry loaders and the DQI circuit match the prior V37
portfolio byte for byte. The advertised improvement is chemistry/invsqrt
refit work. It has no new DQI generator or source-owned decoder construction.

### `prvsiyan/verifier-guided-quantum-circuit-optimization`

The notebook scans attached public inputs, runs official verifiers on distinct
components, and selects the cheapest passing members. Its DQI discussion
selects the known `3fb3bafb` decoder from public evidence and explicitly
reports a public-draw score around 33.40293. It is a portfolio selector, not a
new DQI generator.

## Decision

`CLOSED_NO_GO_PUBLIC_ARTIFACTS`. The latest advertised 33.40543 result is not
an eligible source-owned Top-1 path. Keep the source-owned D80 baseline frozen;
do not launch a full build or submission from these artifacts.

The next admissible trigger remains a source-owned/reproducible DQI design with
Q <= 900 and a measured path toward the approximately 257.362B common-R gate.
