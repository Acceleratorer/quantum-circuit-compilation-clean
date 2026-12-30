---
id: exp-c014
title: Chemistry loaders after exp-c012 - no local AND reduction left
task: chemistry
status: done
date: 2026-12-29
---

## Question

Can the 15 chemistry loaders (3,193 CCX per pass, table `31f132eb`) be cut enough to matter?

## Tools

- [`kmb.py`](kmb.py) reads a `.kmb` circuit: opcodes 33 CX, 34 SWAP, 49 CCX, 17 X, 16 HMR (with a record) or a conditioned Z, and 32 conditioned CZ.
- [`sim.py`](sim.py) runs a loader classically on all 1,219 addresses. The word registers start at the previous batch, since the verifier feeds each recovered batch into the next circuit. It reproduces all 15 loaders of the c012 bundle (outputs and clean workspace); the CCX counts are 243, 238, 202, 197, 202, 238, 202, 238, 202, 197, 198, 238, 202, 198, 198.

## Worth of a saving

One CCX per pass is worth +0.0018 points (T = 12,808, two passes).

| CCX saved per pass | points |
|---:|---:|
| 10 | +0.018 |
| 30 | +0.053 |
| 60 | +0.107 |
| 160 (5%) | +0.288 |
| 320 (10%) | +0.586 |

## Evidence on what is open

The public negative-results ledger (manwithacat) has already closed most routes:

- Structured or shared-dictionary tables: more than 400 mHa (NR-0266).
- Other batch sizes J: J = 5 is optimal (NR-0128, NR-0183, NR-0302).
- More seeds or effort for the open compiler: gains of 1 to 3 per loader, nothing after 270 s (NR-0644).
- Linear pair-cache solves: at most 217 on slot 3, against the published 200 we already use (NR-0648).
- Proven lower bound: only 469 per pass (NR-0625). No slot is proved optimal, so the gap is not evidence of headroom.
- More coded bits on this table: priced out in [exp-c012](../exp-c012/README.md).

A 5 to 10% cut would need new ideas beyond what several teams tried for weeks. Expect about 10 to 60 CCX per pass (+0.02 to +0.1 points) from a multiplicative-complexity rewrite pass over the existing loaders, not the earlier +0.3 to 0.6 estimate.

## AND-reduction pass (2026-12-30): nothing to remove

The domain is 1,219 addresses times two start states (old words forward, new words reverse), so 2,438 points. Each script runs all 15 loaders in a few seconds.

| test | script | result |
|---|---|---|
| A product already computed earlier and erased (keeping it would save a recomputation) | [`slack.py`](slack.py) | 0 of 3,193 |
| A product already an XOR of live wires and the constant | [`slack.py`](slack.py) | 0 |
| Two products sharing an exact factor (or its complement) | [`pairs.py`](pairs.py) | 0 to 32 pairs per loader |
| ... that every later use (operands, erasures, phase fix-ups, outputs) sees together, so x·y1 ⊕ x·y2 = x·(y1 ⊕ y2) merges them | [`merge.py`](merge.py) | 0 |
| A product linearly dependent on the inputs (rank 47) and the other products | [`rank.py`](rank.py) | 0 in every loader |

All 3,193 products are linearly independent, so no rewrite that keeps today's products can drop a Toffoli. A cut needs a new product set (joint re-synthesis of several products, the bilinear step NR-0644 and NR-0648 leave open). That is a research problem with no known method, for +0.0018 points per CCX. The loader direction is closed for us. Reopen only if someone publishes such a solver or a cheaper loader for table `31f132eb`; the daily scan already picks those up.
