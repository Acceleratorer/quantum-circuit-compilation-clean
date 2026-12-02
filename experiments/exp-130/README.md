---
id: exp-130
title: Narrow audit of latest public competition kernels
task: portfolio
date: 2026-12-02
status: closed_no_go_no_new_component
result: Latest public kernels reuse the 33.40543 frontier or weaker components; no submission
---

# exp-130 — narrow audit of latest public competition kernels

## Scope

Pulled the newest public competition kernels listed by Kaggle on 2026-12-02:

- `jinusun/vqcc-lb-33-40543-frontier-headroom-audit`
- `lestep/vqcc-hybrid-v36`
- `varianceofx/vqcc-36-qubit-chemistry-refit`
- `b05204047elias/when-fewer-qubits-cost-less`
- `adisak/vqcc-tutorial-exact-chemistry-loader-simulation`

## Findings

- Jinusun's audit explicitly pins the existing `4c903fac` Invsqrt, `3fb3bafb` DQI, and `4f814bf` chemistry files and concludes that the cheap improvement screens are closed.
- LeStep's hybrid verifier is a portfolio selector over attached public archives; it does not publish a new decoder or inverse generator.
- Varianceofx's refit measures chemistry at `249036176.7794`, above the retained `249036082.2747` chemistry candidate.
- Elias's tutorial keeps the known 36-qubit inverse and 6-anchor DQI and documents no new circuit.
- Adisak's notebook is a loader analysis/tutorial and does not call the official verifier or provide a better portfolio.

## Gate decision

Current evidence still gives:

- rank 1: `35.08412`
- best public frontier: `33.40543`
- best own completed submission: `33.40293`
- retained DQI: about `3.064231e11`
- retained Invsqrt: `60145.7691`
- retained chemistry: `249036082.2747`

No candidate beat the component gates. No archive was assembled or submitted.
