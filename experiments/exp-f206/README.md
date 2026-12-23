---
id: exp-f206
title: Select omitted products and align adjacent encoding batches
task: dfthcsos
status: done
result: All ten masked loaders improved. 3634 CCX per pass at Q405.
date: 2026-12-23
---

## Hypothesis

The ten exp-f205 masked loaders can reduce encoding changes by selecting which products to omit and aligning the linear equations for adjacent batches. Two batches can keep a column unchanged whenever their combined constraints on that column are consistent.

## Prediction

Improve six loaders and save at least 25 CCX against 3653 at Q405. Target local GM above 33.14. Reject any change failing exact XOR and phase checks.

## Method

Inspect the final eight masked functions for independent products and shared factors. Search for partitions with fewer changes using exact binary linear systems, including an initial unencoded batch and a terminal batch with phase repair. Reuse the exp-f205 compiler, pinned components, checks and portfolio tools. Run the default chemistry verifier for an improved candidate.

## Results and conclusion

All ten masked loaders improved, saving 19 CCX per pass. The gate and score predictions fell short. [Official chemistry](verifier.log) passed 78,016 shots at 259,824,529.06. [Plans](plans.json) show that the first feasible selection of products 74 through 78 was competitive for every loader. The planner prunes heuristically. No claim of optimality.

[Batch selection](align.py) begins with products needing no encoding, then uses a restricted set of columns before two full groups. The last group only changes wires in a suffix. The compiler tests phase repair in reverse measurement order, adding a wire when its sign can be written using constants, single wires and pairs of previously added wires. The constant sign is a conditional NEG. Each wire is then measured while all its correction controls are still available.

[Symbolic certificates](proofs.json) and [alternate probes](checks.json) passed. [Tests](../../tests/test_batch_alignment.py) cover the conditional constant sign, rollback of inconsistent constraints, and a repair schedule that requires reordering.

## Reproduction

Use the [source restore guide](../../module/public-portfolio.md) through exp-f205. Run build.py with Python 3.12 and kickmix 1.0.0. Run the default isolated chemistry verifier and assemble.py. Seeds are 206 plus the loader index. Public inputs include Maoxin123 and Moran Zavdi. Inverse and DQI reuse the exp-f188 and exp-f182 reports by digest.

## Status

2026-12-23 verified locally. No submission.
