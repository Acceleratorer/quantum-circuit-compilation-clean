---
id: exp-211
title: Verify public chem_j4 loader archive as a portfolio chemistry replacement
task: dfthcsos
status: planned
date: 2026-12-23
---

## Hypothesis

Alex Chilton's public `chem_j4.qzip` may contain a lower-cost chemistry loader family than the retained exp-188 chemistry while preserving the official 15-loader submission contract.

## Prediction

The archive will either be rejected by the official verifier because it has 19 loaders or pass with a chemistry cost below 244,109,794.95. Promote only on exact official PASS, 15 valid loaders, zero value/phase failures and a lower measured cost.

## Method

Download with Kaggle CLI from `alexchilton/qcc-schur-dqi-rebuild`, stage the archive's `dfthcsos` directory, run the unmodified official verifier, and record the circuit count, hashes and cost. No Kaggle submission.

## Status

2026-12-23 preregistered.
