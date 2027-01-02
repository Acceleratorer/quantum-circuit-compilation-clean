---
id: exp-454
title: Shared J=1 block feasibility pilot
task: dqi
tests: experiments/exp-454-shared-j1-block-screen/screen.py
status: negative_resource_screen
result: exact-prefix sharing plus controlled suffixes costs at least 109750T against an 82056T reserve
---

# Exp-454 · Shared J=1 block feasibility pilot

**Decision: stop.** A variable-length shared circuit was not found in the existing builder. Sharing the exact common instruction prefix of the `m=2..5` Exp-442 circuits and quantum-controlling the remaining suffixes already exceeds the Exp-449 reserve before selector logic or controlled CCX gates are priced.

## Builder constraint

KickMix `CircuitBuilder.push_condition` accepts only a classical `km.b`. It does not provide a coherent selector for a quantum-derived growth index. `multi_controlled_x` can control an X target, but there is no API to quantum-control an arbitrary `Circuit` or a `gf2_*` operation as a unit. The Exp-442 fixed-`m` circuits contain only CX, SWAP, and CCX after compilation, so an explicit primitive-level controlled rewrite is possible in principle, but the builder does not provide that rewrite automatically.

## Bounded resource result

For `m=2..5`, the exact common prefix is 4,109 KMX instructions: 3,885 CX, 32 SWAP, and 192 CCX. Sharing it once leaves 108,803 branch-suffix CX and 755 branch-suffix SWAP instructions. Under a quantum selector, those require at least one Toffoli-like gate per CX or SWAP, for **109,558T**. The shared prefix adds another 192T, giving a modeled minimum of **109,750T** before controlled branch CCX or selector computation. This exceeds Exp-449's **82,056.065T** reserve by **27,693.935T**.

This rejects exact-prefix sharing plus controlled suffixes even for four small `m` values. More extensive algebraic sharing could change the count, but no source-grounded construction or cost model for it exists in Exp-440/442. No generalized circuit was built and no simulator or verifier was run.

## Reproduce

```powershell
python experiments/exp-454-shared-j1-block-screen/screen.py
```

The exact operation counts are in [result.json](result.json).
