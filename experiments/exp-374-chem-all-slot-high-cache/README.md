---
id: exp-374
title: Exact high-only function reuse across W82 Chemistry loaders
task: chemistry
status: closed_no_go_exact_function_reuse_below_gate
date: 2026-12-31
result: All 15 loaders have zero repeated high-only functions and zero live exact-product reuse; the ideal family saving is zero CCX.
---

# Exp-374 — W82 exact high-function reuse screen

## Question

Does the exp-296 cache-lifetime pattern expose identical high-only Boolean products that can be reused across the existing W82 Chemistry loaders, and can that reuse approach the Chemistry-only score gate?

## Method

The runner pins the exp-258 angle table and exp-279 archive by SHA-256. For all 15 W82 KMBs, it classifies every CCX product over all 1,219 legal addresses in both forward and reverse passes. It counts distinct full-domain high-only functions, repeated-function groups, and exact products already present on a live wire. Any direct live reuse is emitted as CX in place of CCX, then checked with the existing exact replay, which verifies output values, HMR phase corrections, selection restoration, and scratch cleanup.

## Result

All 15 parent circuits and all 15 candidates pass full forward/reverse replay. Every high-only product function is distinct within its slot; every slot has zero repeated groups and zero live reuse events. The ideal cross-lifetime memoization ceiling is **0 CCX saved**; the direct candidate also saves 0.

The measured archive contains **3,220** static Toffolis across the 15 slots. Exp-349 reports **3,188** for its incumbent family, a 32-gate discrepancy that this screen does not reconcile. At the exp-349 Chemistry-only gate, the family needs about **998.3** saved CCX from the 3,188 reference, or about **1,008.3** if scaled to the measured archive. The exact-reuse ceiling is below either threshold.

This closes identical high-only product memoization in the pinned emitted networks. A different product basis, factorization, or source table is outside scope.

## Reproduce

```powershell
& 'D:\Code\Kaggle\competitions\Google Quantum AI\.venv\Scripts\python.exe' `
  experiments\exp-374-chem-all-slot-high-cache\all_slots.py
```

See [result.json](result.json) and the unique [eval receipt](../../evals/2026-12-31-exp374-chem-all-slot-high-cache.json). No alternative KMBs or full Chemistry family were emitted; no official Chemistry verifier, submission, commit, or push was run.
