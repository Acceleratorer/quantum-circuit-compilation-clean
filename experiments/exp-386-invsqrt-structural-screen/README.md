---
id: exp-386
title: Two-bit Step-A guard screen for InvSqrt
task: invsqrt
status: closed_no_go_gA2_cost_worse
date: 2026-12-31
result: gA=2 removes 10 static Toffolis but adds one qubit and raises source-generated cost by 690.55; the exact rewrite pass and 4,096-shot boundary-aware simulator checks pass.
---

# Exp-386 — two-bit Step-A guard screen

## Question

In the signed-digit Step-A update, does a two-bit guard replace the one-bit guard's two high-tail corrections with a cheaper single addition?

## Method

Built `gA=1` and `gA=2` versions of the same exp-008 InvSqrt configuration with identical fit tables, angle calibration, and nested-window plan. Each version ran `src/invsqrt/exact.py`, which tracks every legal input value to remove gates whose controls are provably constant or equal/opposite, followed by the KickMix phase simulator on 4,096 shots including boundary inputs. This is not a full-circuit phase proof over every legal input and is not the official competition verifier.

## Result

| Step-A guard bits | Q | Max static Toffolis | Sampled mean | Rotations | Local cost |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 1 (baseline) | 92 | 1,315 | 1,303.8623 | 44 | 148,965.28 |
| 2 | 93 | 1,305 | 1,293.8770 | 44 | 149,655.83 |

The two-bit guard saves **10 static Toffolis** and about **9.99 sampled mean Toffolis**, but the extra qubit makes local cost **690.55 worse**. It does not approach the InvSqrt cost gate, and this source-generated build is not the current Kaggle V4 archive. No candidate was submitted.

## Reproduce

```powershell
..\..\.venv\Scripts\python.exe experiments/exp-386-invsqrt-structural-screen/gA2_screen.py
```

See [`result.json`](result.json), the [evaluation receipt](../../evals/2026-12-31-exp386-invsqrt-ga2-screen.json), and [`run.log`](run.log) for measurements and build chronology.
