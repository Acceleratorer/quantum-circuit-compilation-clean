# Exp-449 · Paired BM resource budget

**Status: unproven; no integrated circuit or candidate.** This note reconciles the Exp-436 arithmetic estimate with the later native pair windows and checks them against V40's current score-equivalent gate.

## Gate and budget

Exp-448 records V40's mean DQI cost at 315,295.015 Toffolis and the fixed-other-task cost needed to tie the 38.59177 leader at 216,955.169 mean Toffolis, with Q=900 and the current repetition factor. This is a score-equivalent tie gate, not a measurement of the leader's DQI. It leaves a required reduction of 98,339.846 Toffolis, or 31.2%, from V40's DQI cost. A tie alone does not beat the leaderboard.

Exp-440 is the most useful native paired-window subtotal so far. Its 224 length-70 fixtures cover 7,840 pairs per traversal at Q=889 and report 65,280 Toffoli-like gates **each way**. A compute plus inverse traversal is therefore 130,560, leaving at most **86,395.169** under the current tie gate for all integration work. With a proposed 2% resource margin, the full DQI screen cap is 212,616.065 and the remaining reserve is **82,056.065**. These are optimistic reserves: the pair kernels receive state-dependent inputs from the host, and the full decoder has not been assembled.

The 65,280 subtotal is the cost of the tested pair stages, including their per-pair correction and controlled-division logic. It does not price coherent production/routing of the raw bank, selected coefficient slices, pivot, correction inputs, or shift selector; BM state updates; complete growth scheduling; whole-decoder restoration; or phase evaluation. Exp-440 explicitly marks native long-gap handling false. Its GF(4) length-eight checks are exhaustive, but its GF(4096) native evidence covers only 224 length-70 fixtures.

## What 101,430T means

Exp-436's `result.json` reports 2,415 nonzero field products for one 35-point power-sum trajectory. Multiplying by the 42-Toffoli field-product price gives `2,415 × 42 = 101,430T`. The README calls this a **one-way product-only subtotal**: it prices the product work for one forward pass of the classical residual-array schedule. It is not a full per-direction decoder cost, a measured complete circuit cost, or the native paired-window total. The schedule's 70 divisions, locator construction, restoration, and phase evaluation are unpriced. The literal two-array layout takes 1,656 qubits, so it cannot be appended to the Q900 prefix.

If one hypothetically had to compute and then uncompute that same product subtotal, it would cost 202,860T and leave only 14,095.169T at the exact tie gate for all omitted work. That is a warning calculation for an unbuildable layout, not a resource estimate for Exp-440. Exp-436's separate `49,980` static-gate figure prices one traversal of balanced native windows over `k=1..34`; it excludes state updates, controls, coefficient routing, and restoration. Keep these figures separate: they describe different partial constructions and must not be added together.

## Bounded pass/fail screen

Before attempting a full decoder build, produce a Q≤900 schedule that replaces the host-supplied inputs with coherent state-derived values and includes every growth case, state update, phase action, and cleanup cost. **Pass the resource screen only if** its complete mean-Toffoli estimate is at most 212,616.065 (2% below the current tie gate) and no input-dependent operation remains unpriced. If it exceeds that cap, or long-gap selection and restoration still lack a circuit and cost, stop this route. A later integrated candidate must pass the official DQI verifier with clean value, phase, and scratch results on the default and two independent validation salts, then score above 38.59177; the resource screen alone does not justify submission.

## Evidence

- [V40 reconciliation and current gate](../../evals/2027-01-02-exp448-v40-reconciliation.json)
- [Exp-436 residual arithmetic and width limit](../exp-436-shared-feedback/README.md), [count receipt](../exp-436-shared-feedback/result.json), and [native window receipt](../exp-436-shared-feedback/window.json)
- [Exp-440 native pair budget and unsupported cases](../exp-440-sparse-pairs/README.md) and [native cost receipt](../exp-440-sparse-pairs/result.json)
- [Exp-438 prefix budget](../exp-438-factor-routing/README.md)
