---
id: exp-186
title: Factor pairs of commuting CCX and CCZ gates
task: all
status: planned
date: 2026-12-23
---

## Hypothesis

Two commuting CCX gates with common controls can share one nonlinear product by conjugating a single CCX with a pair of CX gates. With a shared target and one common control, compute the XOR of the remaining controls in place instead. CCZ triples sharing two operands admit the same XOR trick.

## Prediction

Expect at least 10 disjoint savings in M15 and at least one in V11 at unchanged width. Each unconditional match saves one static and one executed nonlinear gate relative to identical branch outcomes. A zero count refutes the forecast for that circuit.

## Method

Use canonical KMX from exp-184 and exp-185. Move an earlier unconditional gate forward only across commuting operations, with exp-185 read and write barriers. Select disjoint intervals in stream order. Check each identity on all four-wire basis states including phase. Require an official default PASS and improved cost before replacing any exp-183 member.

## Status

2026-12-23 preregistered.
