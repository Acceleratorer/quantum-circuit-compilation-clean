---
id: exp-380
title: Cross-slot high-only Chemistry function reuse
task: chemistry
status: closed_no_go_no_persistent_cross_slot_cache
date: 2026-12-31
result: Five exact high-only functions recur across slots, but the separate KMB members cannot retain a live source wire; safe savings are zero.
---

# Exp-380 — Cross-slot Chemistry cache screen

## Question

Could an exact high-only Boolean product that is unique within each W82 loader, as shown by exp-374, recur in another slot and be reused across the 15-member family?

## Method

The runner reuses exp-374's pinned NPZ and archive and hashes each classified function as an exact 2,438-bit truth table over all 1,219 legal addresses in both passes. Hash collisions are checked against the complete integer mask. It also reruns parent and direct-live candidate replay for every slot, including HMR phase fixes and clean scratch.

## Result

Across all slots there are **1,167** high-only product events and **1,154** distinct full-domain functions. Five functions occur in more than one slot, with 18 events total. If a single cache could persist across every member, those overlaps would save at most **13 CCX**.

The submission and verifier use 15 separate `angle_k_i.kmb` members. Each KMB is parsed and checked from a fresh input state with scratch zero, so a wire cannot stay live from one slot to another. Actual safe cross-slot reuse is therefore **0 CCX**. This is below the measured-archive gate of about **1,009 saved CCX**. No candidate was emitted.

The pinned archive measures 3,220 static Toffolis; exp-349 reports 3,188 for its incumbent. This test preserves both figures and uses the approximate 1,009-gate scale threshold against the measured archive. It closes only cross-slot reuse of identical high-only functions.

## Reproduce

```powershell
& 'D:\Code\Kaggle\competitions\Google Quantum AI\.venv\Scripts\python.exe' `
  experiments\exp-380-chem-cross-slot-cache\cross_slot.py
```

See [result.json](result.json) and the unique [eval receipt](../../evals/2026-12-31-exp380-chem-cross-slot-cache.json). No shared docs, alternate KMB, full family, submission, commit, or push was made.
