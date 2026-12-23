---
id: exp-f176
title: Exact linear synthesis screen for V6 cleanup
date: 2026-12-22
status: done
result: No single-gate replacement at any of 33 sites.
task: invsqrt
---

## Hypothesis

Some nonlinear corrections in the final V6 cleanup may be linear combinations of available single and pair phases on the valid domain. A Clifford replacement must include the measured sign missed by exp-f173.

## Prediction

Expect at least one replaceable CCZ or CCX, saving at least 0.125 expected Toffolis at Q36 (4.5 cost units). Reject the local rewrite if no exact identity exists.

## Method

Use bit-parallel truth tables for the input bits and threshold flags at HMR q31 b2310. Follow both branches at each HMR. For each CCZ, reduce the cubic truth table against constant, linear and quadratic terms on live wires. For CCX use affine terms excluding the target. A failed span test on even a subset refutes a universal identity. Require full-domain proof and official verification for any promoted change.

## Results and conclusion

The prediction failed. Two simulator seeds agreed with the incoming wire model over 8,897 valid inputs of Hamming weight one through four. All 16 steering paths cleared the scratch register. None of the 33 target functions was in its allowed span on this subset. This rules out these individual substitutions in the tested wire basis. Joint rewrites and different measurement schedules remain open.

Run `.venv/Scripts/python.exe -I experiments/exp-f176/screen.py` from the repository root with the pinned V6 file in `tmp/v6.kmb`. No new circuit was generated for scoring.

## Status

2026-12-22 closed after exact subset rejection.
