---
id: exp-202
title: Replace inverse cubic phases with quadratic phases on live wires
task: invsqrt
status: planned
date: 2026-12-23
---

## Hypothesis

Some CCZ phases in the exp-188 inverse can be expressed as XORs of single and pair products of live wires, including wires used by previous carry gates.

## Prediction

Expect at least one of the 32 CCZ sites to admit a quadratic representation on all sampled branches. Target cost below 59140 at Q36. Reject any change with a phase error or a failing full verifier.

## Method

Instrument the exp-189 fixed-branch simulation on valid inputs. At each executed CCZ, reduce its sign against a GF(2) basis of all single-wire and pair phases. Intersect solutions across traces by concatenating samples. For surviving sites validate the identity on the full domain with explicit treatment of classical outcomes, then run the official inverse verifier before promotion.

## Status

2026-12-23 preregistered.
