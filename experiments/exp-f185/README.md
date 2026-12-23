---
id: exp-f185
title: Commuting nonlinear gate pairs on M15 and V11
task: all
status: done
result: Zero exact pairs among 269871 M15 and 1208 V11 unconditional CCX and CCZ gates.
date: 2026-12-23
---

## Hypothesis

An identical pair of involutions can be removed when intervening gates commute with both. This may reduce Toffoli cost without changing width.

## Prediction

Expect at least one pair on M15 and fewer than 10 on V11. A zero count rejects this particular local optimization on that circuit.

## Method

Scan the pinned KMX exports of M15 and V11. Match unconditional CCX by unordered controls and fixed target, CCZ by unordered triple. Invalidate a pending pair if its controls are written or its target is read. Treat all operands of measurement, swap and unsupported operations as both read and written. Retain unconditional candidates across guarded operations only if they commute. Report disjoint matches and verify any promoted rewrite with the official verifier.

## Results and conclusion

The M15 prediction failed. The V11 count was below ten as expected. The [scanner](pairs.cpp) found no commuting pair in either circuit. The [results](results.json) cover 269,871 of 316,817 M15 CCX and CCZ gates and 1,208 of 1,684 on V11. The remaining gates are guarded. V11 also has 60 controlled swaps outside this search. No candidate was generated for verification.

The scanner stores the last unconditional occurrence of each normalized gate. A later write to either control, a write to a phase operand or a read of a target blocks cancellation. Guarded operations update these barriers. The rule deliberately misses cancellations that require propagating a basis change or proving guards equivalent.

After [exp-f184 export](../exp-f184/README.md) and [V11 restore](../exp-f183/README.md), run `.venv/Scripts/python.exe -I experiments/exp-f185/run.py`. Use the same kickmix and g++ versions as exp-f184. See [tests](../../tests/test_nonlinear_pairs.py) for both accepted and rejected sequences.

## Status

2026-12-23 complete. Next examine shared-control products whose targets can be combined with Clifford gates.
