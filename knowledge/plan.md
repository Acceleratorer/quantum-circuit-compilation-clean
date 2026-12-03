---
id: plan
updated: 2026-12-03
direction: source_owned_dqi_near_rank1_gate
status: no_active_build_waiting_for_new_quantified_source_lead
latest_audit: exp-147 source DQI screen; no screened lead clears the resource gate
---

## Objective

Continue toward a prize-eligible Top-1 result. A leaderboard score from public compiled circuits is useful as a reference, but does not satisfy the source-owned generator requirement. The latest public leaderboard snapshot places Accelra at rank 94 with 33.62285, 1.54514 points behind rank 1 at 35.16799. The best eligible source-owned submission remains exp-065 at 28.71611.

## Current engineering gate

The retained source-owned decoder baseline is approximately Q=890 and 359,300.734 mean Toffolis. Exp-120 derived a 257.362B tie gate at leader score 35.08412. Re-scaling that fixed-component gate to the 2026-12-03 leader score 35.16799 gives a current common-R DQI target of 255.525B, or about 270,799 mean Toffolis at Q=890 and fixed repetition factor. This is a derived tie target, not a measured leader component cost. The cheapest circuit in the refreshed public manifest is 305.028B and is not a source generator. Do not launch a large build, private verifier job, or submission until a source-owned algorithm has an explicit resource screen close to that gate.

## Latest evidence

- Exp-136 (59271837) completed at 33.62172; exp-137 (59272114) completed at 33.62285. Both are public compiled-circuit archives, not eligible source-owned submissions.
- Exp-139 refreshed the public manifest and audited recent notebooks. The analysis notebook adds no circuit; newest archive/refit notebooks reuse known DQI hashes; no public kernel from rank 1's members exposed a new VQCC decoder.
- The best public DQI remains about 19.37% above the source-owned common-R gate.
- Exp-145's newest public 33.62335 lead keeps the exact same DQI hash `3fb3bafb` and measured cost `306.423B`; its gain is chemistry weights only. See [exp-145](../experiments/exp-145/README.md).
- Exp-147 screened eight DQI-related notebooks; the only published source-built point was about Q=892 and 0.40M mean Toffolis, above the gate. See [exp-147](../experiments/exp-147/README.md).
- Recent bounded screens (exp-110 through exp-139) closed selector, rank, scan, and public-artifact leads without an admissible near-gate source construction.

## Reopen conditions

1. A source-owned DQI design has a defensible resource estimate near 255.525B, including width, Toffolis, cleanup, and phase correctness; or
2. New primary evidence supplies a materially better source-level construction or a verified Top-1 candidate that can be independently attributed and rebuilt.

Then rebuild from source, run the official verifiers, record exact hashes and salts, compare the complete portfolio score, and only submit a distinct candidate with evidence of improvement.
