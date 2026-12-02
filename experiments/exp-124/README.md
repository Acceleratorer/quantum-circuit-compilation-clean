---
id: exp-124
title: Bounded screen of H168 64-row invsqrt coefficient table
task: invsqrt
date: 2026-12-02
status: closed_no_go_source_and_resource_gate
---

# exp-124 — H168 bounded screen

H168 proposes an own 64-row coefficient table with the existing invsqrt
arithmetic. The available evidence is the public idea ledger only:

- full-domain model pass: 0 failing inputs;
- worst error/tolerance ratio: `0.9098` versus `0.9488` for stock;
- loader estimate: `29` ANDs versus `28` for stock;
- no complete circuit, output archive, width ledger, Toffoli count, or official
  verifier receipt.

The related H167 source notes that the own 64-row body was exact only at a
quick `Q=55` screen with `Q*C ≈ 95,940`, above the stock invsqrt frontier
(`Q*C ≈ 80,163`). H168 does not provide a new construction that removes that
resource deficit; it adds one estimated loader AND and has no measured circuit
cost.

## Decision

`CLOSED_NO_GO_SOURCE_AND_RESOURCE_GATE`.

Do not launch a private build or submission from H168. Reopen only when a
reproducible source bundle supplies a complete circuit and a quantitative path
to the portfolio gate. The notebook source is preserved at
`kaggle/staging/exp124/kadirov/before-you-spend-a-submission-141-vqcc-ideas.ipynb`.
