---
id: exp-f202
title: Replace inverse cubic phases with quadratic phases on live wires
task: invsqrt
status: done
result: All 32 individual CCZ sites rejected across 28 fixed traces.
date: 2026-12-23
---

## Hypothesis

Some CCZ phases in the exp-f188 inverse can be expressed as XORs of single and pair products of live wires, including wires used by previous carry gates.

## Prediction

Expect at least one of the 32 CCZ sites to admit a quadratic representation on all sampled branches. Target cost below 59140 at Q36. Reject any change with a phase error or a failing full verifier.

## Method

Instrument the exp-f189 fixed-branch simulation on valid inputs. At each executed CCZ, reduce its sign against a GF(2) basis of all single-wire and pair phases. Intersect solutions across traces by concatenating samples. For surviving sites validate the identity on the full domain with explicit treatment of classical outcomes, then run the official inverse verifier before promotion.

## Results and conclusion

The prediction failed. Each site has a counterexample to a fixed quadratic replacement at the same point. [Results](results.json) list the last trace needed per site, including combined draw counts when earlier samples admitted a fit. The final rejection occurred on seed 226. No candidate reached verification. This screen does not exclude moving the phase to another point in the circuit.

Run screen.py with the restored exp-f188 inverse. The exp-f189 scan callback observes only executed CCZ gates. Traces 0, 1 and random use 4,096 inputs, followed by seeds 202 through 226 with 32,768 draws per trace.

## Status

2026-12-23 screen complete. Retain exp-f188 inverse.
