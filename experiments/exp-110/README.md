---
id: exp-110
title: Paired n=8/7 descent-return ABI and resource screen
task: dqi
status: closed_no_go_full_build
date: 2026-12-02
inputs: source-text screen plus deterministic selector/resource accounting
---

# exp-110 — paired ABI/resource screen

This experiment screens the published paired descent/return modules before
starting another D80-sized build. It does not compile a candidate circuit and
it does not submit to Kaggle.

## What was checked

- The ABI between `dqi_zn_pdl2.py` (paired descent), `dqi_z2_pdr.py` (paired
  return), and `dqi_int_pdrfix.py` (double-gap repair).
- Ordinary, single-gap, and double-gap state carriers.
- Forward and reverse hooks, quotient words, payload heads, gap flags, scale
  masks, phase debt, normalization restoration, scratch allocation, and
  repayment.
- Source hashes and an AST-based primitive-operation/resource ledger.

The source manifest is in `source_manifest.json`; the structured ABI is in
`abi_table.json`; the reproducible ledger is `resource_screen.py`.

## Result

The interface is concrete enough for a small synthetic probe. The direct
repair documented by the source is only about **4 T per block-direction for
two payloads**. Even a deliberately generous eight-block, two-direction
accounting gives 64 T of direct repair credit. The current source-owned D80
baseline is 359,300.734 native mean T, while the refreshed common-R tie gate
requires approximately 57,861 T of reduction from that line. The present
screen supplies no evidence for the missing reduction, and the source itself
says a third adjacent double-gap law is not repaired.

Decision: **do not launch a full build or submit**. The next admissible step is
an isolated synthetic n=8/7 forward/return probe. Promote to a full build only
if that probe exposes a measured reduction in the five-digit range and passes
ordinary/single-gap/double-gap checks in both directions.

## Provenance

The source files are read from the retained source-owned D80 workspace. No
compiled public circuit, private submission archive, or rank-1 archive is used
as an input.
