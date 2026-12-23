---
id: exp-f193
title: Audit arbitrary target words against the chemistry XOR specification
task: dfthcsos
status: done
result: 14 of 15 public loaders disagree with the documented XOR on alternate target words.
date: 2026-12-23
---

## Hypothesis

The documented ANGLE_k map requires the same XOR delta on every target word. The two official traversals sample only one input and its image at each address. Word-dependent controls in exp-f192 motivate an independent check.

## Prediction

Expect at least one loader whose action differs from the documented XOR on a one-bit target change. If confirmed, flag the portfolio as a verifier benchmark pending correction.

## Method

Read the competition SCORING_README and scoreinfra/circuits.py. Compare the delta on the required forward input to the delta on zero and on each of 35 individual target bits over every legal address. Recheck counterexamples directly with kickmix, including scratch and phase. Do not change or submit any circuit in this audit.

## Results and conclusion

The [audit](results.json) found 410,468 differing outputs among 658,260 combinations of loader, address and target. Loaders 1 through 14 each have a direct counterexample on address 3 with target zero. Loader 1 should XOR 30,125,375,458 but returns 4,315,790,587. Each counterexample was reproduced in kickmix with 64 shots. All restored the selection and scratch with no phase flips. Loader 0 passed these probes.

The [competition data](https://www.kaggle.com/competitions/google-verifiable-quantum-circuit-compilation/data) describes the XOR map in dfthcsos/SCORING_README.md lines 236–250. The scoring implementation checks the two sequential traversals. These are different properties. The result concerns the documented action and does not adjudicate eligibility or anyone else's submission. See also [exp-006](../exp-006/README.md) on earlier borrowed sign bits.

## Status

2026-12-23 complete. Run audit.py after restoring exp-f175. Treat exp-f175, 182, 183 and 188 as sequential verifier benchmarks.
