---
id: exp-353
title: BM phase and direct PGZ decoder resource gates
task: dqi
status: closed_no_go_screened_architectures
date: 2026-12-31
result: The optimistic BM phase-only estimate is 308,714T before BM reverse/workspace overhead; a straightforward degree-35 PGZ solve alone estimates 649,740T.
---

# Exp-353 — BM phase and direct PGZ resource gates

## Question

Can a DQI decoder family distinct from the tracked generator clear the current
source-owned DQI tie gate of 217,126 mean Toffolis at Q≈900?

## BM phase-only route

The published reversible BM design avoids materializing each error value, but
still computes an inverse derivative polynomial with a half-degree EEA and
reverses it after the phase scan. A deliberately optimistic local estimate
adds 141,071T for BM forward, 30,492T for evaluator transform/restore, 45,045T
for the phase scan, and 3,166T for monicization. That subtotal is 219,774T,
already above the 217,126T gate. Adding 88,940T for the phase EEA forward and
reverse gives 308,714T before BM reverse or uncertain workspace overhead.
At Q≈890 this is about 274.8M Q·T, roughly 1.41× the Q·T gate.

Primary source: [Gu et al., *Discovering state-of-the-art quantum circuits
with large language models*, §I.1](https://arxiv.org/html/2610.22367v1). This
screen uses its published algorithm/resource facts; no source code was copied
into the repository.

## Direct PGZ Hankel route

At maximum locator degree 35, a favorable ordinary Gaussian solve has about
15,470 variable GF(2¹²) products: 14,280 elimination updates, 595 factor
products, and 595 back-substitution products. The tracked arithmetic prices a
GF(2¹²) product at 42T, so the locator solve alone estimates to 649,740T,
432,614T over the full target. A dense 35×36 augmented matrix would occupy
15,120 qubits. Structured storage can lower width, but recomputation raises
the Toffoli estimate.

Sources: [UMD lecture notes, p. 40](https://www.terpconnect.umd.edu/~abarg/626/626-PartII.pdf#page=40)
and [Blahut §6.6](https://user.eng.umd.edu/~abarg/CQC/PGZ.pdf#page=3). The
649,740T figure is an implementation estimate for direct elimination, not a
lower bound on all Hankel solvers.

## Decision

Close the direct BM-phase estimate and naïve PGZ solve as candidate routes.
Reopen only with a concrete structured solver or phase identity and a complete
reversible resource estimate below the Q·T gate. No official verifier or
Kaggle submission was run.

See the [structured receipt](../../evals/2026-12-31-exp353-dqi-algorithm-screen.json).
