---
id: exp-103
title: Audit Maoxin 33.314 public kernel for source ownership
task: portfolio
tests: experiments/exp-103/audit_public_kernel.py
status: closed_no_go_provenance_and_score_gate
date: 2026-11-30
result: The 37-qubit inverse is embedded and hash-checkable, but DQI and chemistry are copied public artifacts; the declared clean projection is 33.31432 and the DQI component remains above the source-owned tie gate.
---

# exp-103 — Maoxin 33.314 public kernel audit

This experiment parses the public notebook
`maoxin123/qcc-33-314-37-qubit-invsqrt-at-60-639` as JSON and source text.
It does not import or execute the notebook, extract its circuit blob, run a
verifier, or use any compiled circuit as a build input.

## Findings

- Notebook SHA-256: `7debc4b58d33f225a3205fa420084bfe748603a459e1eab864ef4bafb212c523`.
- The inverse component is embedded as an LZMA/base64 payload with declared
  SHA-256 `fb9f8e5aa5cee8b1f65dfd0e3c30e134478f411d3f4ac01158152000ac02cda0`.
- The DQI file, 15 chemistry loaders, and `submission.npz` are selected from
  public inputs by pinned SHA-256 and copied into a submission directory.
- The notebook contains no editable DQI or chemistry generator. Its only
  build-like work is archive staging followed by official verifier calls.

The notebook's declared component table is approximately 37 qubits / 60,639.93
for inverse square root, 900 qubits / 305.025B for DQI, and 405 qubits /
249,036,788.09 for chemistry. It reports a default-draw GM near `33.2635`
and a clean public projection near `33.31432`.

## Decision

Close this lead. It is useful as a measurement reference for the strong
inverse, but it does not provide a source-owned full portfolio. The public DQI
cost is also far above the approximately `266.715B` DQI cost needed to tie the
current rank-1 score with the best known inverse and chemistry components.
Do not submit this notebook or copy its compiled artifacts into a candidate.

The machine-readable receipt is
[`evals/2026-11-30-exp103-maoxin-37q-audit.json`](../../evals/2026-11-30-exp103-maoxin-37q-audit.json).
