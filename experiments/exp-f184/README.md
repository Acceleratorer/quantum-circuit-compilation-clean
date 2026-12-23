---
id: exp-f184
title: M15 scratch lifetime and feasible width targets
task: dqi
status: done
result: Peak 60 scratch, no reuse gain. Even Q840 needs 12.10% lower mean Toffolis.
date: 2026-12-23
---

## Hypothesis

Some M15 scratch lifetimes may be disjoint, allowing physical wires to be shared without extra Toffolis. The official interface requires 70 disjoint 12-qubit inputs, so the previous 787-qubit target is impossible.

## Prediction

Expect the conservative allocator to reach at least 899 total wires at peak, saving at most one. Even at 840 wires, expect over 10% further Toffoli reduction to tie the leaderboard at fixed repetition factor.

## Method

Pin the exp-f182 M15 hash and export KMX with kickmix. Reserve the 840 syndrome wires and scan the remaining 60 in operation order. Count usage from first gate through unconditional reset, retaining conditional resets conservatively. Report peak allocation, its first location and duration. Cross-check against the official receipt and compute width-dependent mean Toffoli thresholds using exp-f183 costs. This is a static screen. Require full verification before promoting any rewrite.

## Results and conclusion

The prediction held. The [scan](results.json) covers all 211,911,715 operations and 54,145 register declarations. Its 316,817 CCX and CCZ gates match the [official static count](../exp-f182/dqi.json). All 60 scratch wires were allocated at line 131,444,153. The peak occurs on 35,282,073 lines, counting the reset gate before release. The allocator releases 24,851 unconditional scratch resets and conservatively retains 1,348 guarded resets. This count measures textual occupancy, not execution frequency. It does not rule out earlier release via uncomputation, branch analysis or a new schedule.

The [official verifier](https://www.kaggle.com/competitions/google-verifiable-quantum-circuit-compilation/data) requires 840 disjoint syndrome qubits. Even allocating zero scratch with the same mean and repetition factor would project to 35.41706. At Q840 the required mean is at most 277,492.09, down 12.10%. A screen alone creates no new circuit to verify.

## Reproduce

Restore [M15](../exp-f182/README.md) and allow 4 GB for the local KMX file. Use Python 3.12, kickmix 1.0.0 and g++ 13.2 from the repository root.

```powershell
$d = "experiments/exp-f184"
.venv/Scripts/python.exe -I "$d/export.py"
g++ -std=c++20 -O3 "$d/scan.cpp" -o "$d/out/scan.exe"
.venv/Scripts/python.exe -I "$d/report.py"
```

## Status

2026-12-23 complete. Next check exact cancellation of commuting nonlinear gates.
