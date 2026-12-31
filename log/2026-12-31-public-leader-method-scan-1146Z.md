# Public leader-method scan — 2026-12-31 11:46 UTC

Read Kaggle discussion topics #771192, #772707, and #772899, including available comments. This scan found no disclosure of Entangled Team's submitted circuit or its private recipe.

## What the posts establish

- **#771192, Tony Li, Dec 22:** reports a public score of **36.97325** at 00:48 UTC and estimates **38 days, 12 hours, 48 minutes** at rank 1 across 23 separate lead intervals. The five comments are congratulations; there are no circuit details.
- **#772707, Gatekeeper, Dec 26:** analyzes 1,018 public notebooks. It reports a 449-notebook copy network, 121 notebooks setting 398 records worth +16.96932 estimated points, and five public notebooks tied at **33.95328**. Its estimated frontier rose from 11.98052 to **33.95330**. This is a public-circuit attribution, not an official leader submission or leaderboard score.
  - The largest listed structural jump is **+3.33549** record points from #34, combining a narrower Schur decoder with a Bézout transform.
  - The “The Real $150K…” public notebook assembles an inverse from #35 and a decoder from #4, plus a cheaper chemistry bundle. The post does not identify it as Entangled Team’s submission.
  - The author estimates record points as `previous score × ((old task cost / new task cost)^(1/3) − 1)`. Mina Gayid’s comment flags order sensitivity and the zero-DQI-failure assumption.
- **#772899, manwithacat, Dec 26:** observed Entangled Team at **38.08534** at 17:13 UTC. The public best was **33.96825 observed**, with **33.96823** recomputed from best-per-task components:
  - invsqrt: hash `6e0676676da0`, 36 qubits, cost 58,584;
  - DQI: hash `316ce3d9772d`, 900 qubits, zero-failure cost 3.0433 × 10¹¹;
  - chemistry: hash `55cf9fb64029`, 405 qubits, cost 2.4373 × 10⁸.
  These are public frontier files, not disclosed Entangled files. The Dec 31 leaderboard receipt in this repo records Entangled at **38.57265**, so the Dec 26 figures are historical.

## Actionable leads, with caveats

1. **Try a structural DQI improvement.** The largest public jump in #772707 is a narrower Schur decoder plus Bézout transform. Source notebook: [15 Loaders · 6 Fewer Toffolis](https://www.kaggle.com/code/lightningv08/33-94229-15-loaders-6-fewer-toffolis).
2. **Measure zero-safe M15 inversion across salts.** #772899 links the [M15 zero-divisor analysis](https://www.kaggle.com/competitions/google-verifiable-quantum-circuit-compilation/discussion/772837): some transformed 24-bit inputs to GF(2²⁴) inversion are zero, causing unflagged value failures. The briefing reports about 0.6 failures per 102,400-shot run; in a 48-draw sweep, related files were clean only 38–46% of draws. Its proposed 24→12→6 zero-safe inversion costing below roughly +0.27% Toffolis is an author estimate, not a verified result. Validate against the official verifier and private-draw risk before treating it as a score gain.

## Limits

The notebook-family study uses the [Current Picks V95 dataset](https://www.kaggle.com/datasets/manwithacat/vqcc-apache-public-picks/versions/95), assumes zero DQI failures, and says it did not rerun the verifiers. The Dec 26 briefing’s component costs and draw-risk figures are also public research estimates. None of these posts explains the roughly 4.6-point gap between the public composite frontier and the Dec 31 leader score.

## Sources

- [#771192 — How Entangled Team May Have Secured the Longest Leader Award](https://www.kaggle.com/competitions/google-verifiable-quantum-circuit-compilation/discussion/771192)
- [#772707 — VQCC notebook families and score contributions across 1,018 public notebooks](https://www.kaggle.com/competitions/google-verifiable-quantum-circuit-compilation/discussion/772707)
- [#772899 — Entangled passes 38; public frontier and DQI risk](https://www.kaggle.com/competitions/google-verifiable-quantum-circuit-compilation/discussion/772899)
- [#4 QCC: Phase Checks and Shorter XOR Networks](https://www.kaggle.com/code/atakanaldemir/qcc-phase-checks-and-shorter-xor-networks)
- [#1 The Real $150K…](https://www.kaggle.com/code/manwithacat/the-real-150k-was-the-friends-we-made)
- [#772837 — Why the M15-family DQI decoders fail about once per 170k shots](https://www.kaggle.com/competitions/google-verifiable-quantum-circuit-compilation/discussion/772837)
