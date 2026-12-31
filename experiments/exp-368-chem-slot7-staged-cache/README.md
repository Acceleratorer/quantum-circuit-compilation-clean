---
id: exp-368
title: Slot-7 exact high-function cache reuse gate
task: chemistry
status: closed_no_go_exact_high_function_reuse
date: 2026-12-31
result: Slot 7 has 143 high-only AND events and 143 distinct full-domain functions; exact repeated-function caching has a zero-Toffoli savings ceiling.
---

# Exp-368 — Chemistry slot 7 staged cache test

## Question

Can the exp-296 high-function lifetime lead reduce slot 7's 239 static Toffolis by reusing an identical high-only Boolean product across allocations, including when an identical product is already live?

## Method

The runner reads the pinned exp-258 angle table and exp-279 KMB archive, verifies their expected hashes, and replays slot 7 across all 1,219 legal addresses in both forward and reverse directions. It classifies every CCX product using the exp-296 full-domain classifier. The direct emitter substitution changes a high-only CCX to CX only when another live wire has exactly the same Boolean function across that full domain. `replay.check_ops` then checks values, every HMR phase correction, address restoration, and zero scratch.

## Result

The parent circuit passes exact replay at **239 static Toffolis, 128 qubits**. Its **143** high-only product events are all distinct full-domain functions. There are no repeated groups and no already-live identical products. Even an ideal, zero-cost memoization of all repeated existing functions therefore saves **0** Toffolis. The emitted candidate has the same 239/128 counts and passes exact replay; no alternate KMB was emitted.

The chemistry-only score gate is 166,834,426 versus the incumbent 242,895,129.49, requiring a 31.31% reduction. Across 3,188 incumbent static Toffolis in 15 slots, that is about 998 saved gates total, or 67 per slot on average. This exact-function reuse class cannot meet that scale. The result does not rule out a new product basis, factorization, or synthesis model.

## Reproduce

```powershell
& 'D:\Code\Kaggle\competitions\Google Quantum AI\.venv\Scripts\python.exe' `
  experiments\exp-368-chem-slot7-staged-cache\staged_cache.py
```

The structured result is in [`result.json`](result.json); the unique evaluation receipt is [`evals/2026-12-31-exp368-chem-slot7-staged-cache.json`](../../evals/2026-12-31-exp368-chem-slot7-staged-cache.json). No full Chemistry family was built, no official verifier was run, and no submission was made.
