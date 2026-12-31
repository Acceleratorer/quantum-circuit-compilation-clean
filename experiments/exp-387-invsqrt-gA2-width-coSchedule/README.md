---
id: exp-387
title: InvSqrt gA=2 guard lifetime and width co-schedule
task: invsqrt
status: closed_no_free_guard_reconstruction
date: 2026-12-31
result: Step A leaves both gA=2 guard bits nonzero on the legal domain; neither is a free XOR of the stable Step-B data, so the +1 width cannot be removed by a CNOT-only co-schedule.
---

# Exp-387 — gA=2 guard lifetime and width co-schedule

## Lifetime

In [`build_hsplit`](../../src/invsqrt/build.py#L546), the Step-A guard is allocated, passed to the forward `sd_step`, then carried across Step B forward and inverse before being passed to `sd_step` inverse and freed (lines 548, 552–568). `win_step` has no guard argument. It never uses or changes those wires during B, but `sd_step` inverse needs the post-A guard state to reverse the A rows.

## Exact value check

The runner constructs only Step A with the same exp-008 parameters and propagates packed Boolean values over all **3,133,452** legal inputs. The post-A `T` register matches the model for every input. Both guard bits are nonzero on reachable inputs: **513,171** and **213,453** ones.

I tested whether either guard can be cleared and reconstructed using only free XOR/NOT operations on Step-B-stable data: normalized `x`, `C2`, post-A `T`, initial `L`, persistent measured `H` bits, and active shift flags. Neither guard function is in the affine span of those inputs. This rules out a CNOT-only cleanup route. A nonlinear recomputation could exist, but it would need its own exact synthesis and Toffoli budget.

## Decision

There is no safe no-cost way to release gA2 across Step B in this build. The current implementation must preserve its carry state until A inverse. No full-circuit rewrite was attempted because the free reversible co-schedule is ruled out and the candidate saves only 10 static Toffolis before accounting for any nonlinear reconstruction.

## Reproduce

The script uses the local Exp-386 generated lookup table, the tracked Exp-008 config, and the sibling workspace's `exp210_kit/python/bltc/replay.py`. The generated table and replay helper are not tracked; their SHA-256 values are stored in `result.json`.

```powershell
..\..\.venv\Scripts\python.exe experiments/exp-387-invsqrt-gA2-width-coSchedule/guard_lifetime.py
```

The full-domain result is in [`result.json`](result.json). This is a Step-A value/lifetime check, not a full-circuit phase verifier or competition submission.
