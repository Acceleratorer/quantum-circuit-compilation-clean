---
id: exp-176
title: Exact linear synthesis screen for V6 cleanup
date: 2026-12-22
status: planned
task: invsqrt
---

## Hypothesis

Some nonlinear corrections in the final V6 cleanup may be linear combinations of available single and pair phases on the valid domain. A Clifford replacement must include the measured sign missed by exp-173.

## Prediction

Expect at least one replaceable CCZ or CCX, saving at least 0.125 expected Toffolis at Q36 (4.5 cost units). Reject the local rewrite if no exact identity exists.

## Method

Use bit-parallel truth tables for the input bits and threshold flags at HMR q31 b2310. Follow both branches at each HMR. For each CCZ, reduce the cubic truth table against constant, linear and quadratic terms on live wires. For CCX use affine terms excluding the target. A failed span test on even a subset refutes a universal identity. Require full-domain proof and official verification for any promoted change.

## Status

2026-12-22 preregistered.
