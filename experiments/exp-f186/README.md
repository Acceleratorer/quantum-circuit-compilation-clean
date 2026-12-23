---
id: exp-f186
title: Factor pairs of commuting CCX and CCZ gates
task: all
status: done
result: Zero shared-product matches on both M15 and V11.
date: 2026-12-23
---

## Hypothesis

Two commuting CCX gates with common controls can share one nonlinear product by conjugating a single CCX with a pair of CX gates. With a shared target and one common control, compute the XOR of the remaining controls in place instead. CCZ triples sharing two operands admit the same XOR trick.

## Prediction

Expect at least 10 disjoint savings in M15 and at least one in V11 at unchanged width. Each unconditional match saves one static and one executed nonlinear gate relative to identical branch outcomes. A zero count refutes the forecast for that circuit.

## Method

Use canonical KMX from exp-f184 and exp-f185. Move an earlier unconditional gate forward only across commuting operations, with exp-f185 read and write barriers. Select disjoint intervals in stream order. Check each identity on all four-wire basis states including phase. Require an official default PASS and improved cost before replacing any exp-f183 member.

## Results and conclusion

Both predictions failed. Among 269,871 M15 and 1,208 V11 unconditional CCX and CCZ gates, none met the forward commutation and sharing rules. See [counts](results.json) and [four-wire identity checks](../../tests/test_nonlinear_pairs.py). This excludes only these direct substitutions. No replacement circuit was produced.

Run `.venv/Scripts/python.exe -I experiments/exp-f186/run.py` after exp-f184 export and exp-f183 restore. Match data uses one-based lines and type numbers 0 (shared controls), 1 (shared target) and 2 (CCZ).

## Status

2026-12-23 closed after static rejection.
