---
id: exp-452
title: J=1 variable-growth block resource screen
task: dqi
tests: compile Exp-442 build(m) for m=2..35
status: negative_resource_screen
result: 34 fixed-m branches total 351270T one way against an 82056T reserve; shared variable-length circuit unmeasured
---

# Exp-452 · J=1 variable-growth block screen

**Decision: reject the direct fixed-`m` branch table; no general coherent block circuit is currently grounded inside budget.** This is a resource-only screen of the existing Exp-442 builder. It does not rule out a new shared variable-length circuit.

## Probe

Exp-442's `build(m)` compiles a raw-input circuit for one compile-time growth index `m`. The input must have a geometric prefix through `m−1`, with the noninitial growth at `m`; it does not derive or select `m` from raw moments. I compiled all supported fixed choices `m=2..35` with the project Python 3.13 environment and recorded `operation_statistics().num_toffoli_like` for each. No KMB files were written and no simulator or official verifier was run.

The 34 fixed branch bodies sum to **351,270T one way** at Q=876, before adding a coherent selector or controlling any branch gate. This is 4.28× the **82,056.065T** integration reserve in Exp-449. A full forward/reverse table would be 702,540T before selector overhead. The most expensive single branch (`m=35`) is 25,596T each way, but it leaves only 30,864.065T for all selector, other growth cases, phase, and cleanup work if placed on top of Exp-440's paired subtotal.

The direct table therefore fails the budget. A shared padded-series implementation might avoid summing branch bodies, but Exp-440/442 provide no circuit or measured cost for that sharing, and this screen does not assume it.

## Reproduction

From the repository root, use the project Python environment:

```powershell
python -c "import sys; sys.path.insert(0, 'experiments/exp-442-gap-block'); import block; counts=[(m, int(block.build(m).operation_statistics().num_toffoli_like)) for m in range(2,36)]; print(counts); print(sum(t for _,t in counts))"
```

The measured per-branch counts and budget comparison are in [result.json](result.json). Exp-442's fixed-schedule correctness evidence remains in its own [report](../exp-442-gap-block/README.md); Exp-452 makes no generalized correctness claim.
