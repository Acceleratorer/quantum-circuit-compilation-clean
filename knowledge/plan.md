---
id: plan
updated: 2026-12-31
direction: source_owned_dqi_large_reduction
status: public_exp350_complete_loser; no_current_source_owned_route_clears_dqi_gate
latest_audit: live 38.57265 leader; no public leader source found; DQI gate rebased
---

## Objective

Continue toward a prize-eligible Top-1 result. The latest confirmed team score is 34.03343 (ref 60762741); the 2026-12-31 12:58:59 UTC snapshot places AnhBaChaCu at 656 / 6,157 ranked teams with leader 38.57265. Its archive provenance is not recorded here. Exp-350 completed at 33.98149 and does not satisfy the source-owned generator requirement. The best previously recorded source-owned submission remains exp-065 at 28.71611.

## Current engineering gate

The official score is the geometric mean of the three reference-cost ratios. Holding the exp-348 non-DQI costs fixed, moving from 34.03312 to the observed leader score 38.57265 requires a DQI cost near 209.510B. At Q=900 and fixed R=1.1912604648, that is about 217,126 mean Toffolis. This is a score-equivalent DQI-only tie target, not a measured leader component cost; the leader may also have lower costs in the other tasks. Ref 60762741 completed at 34.03343, but its component costs and exact archive are not available here, so the gate remains anchored to exp-348. The public exp-350 C43 manifest estimate is 305.017B with 25/48 sampled failure draws, far from this gate and without raw per-salt receipts.

## Latest evidence

- Exp-350 used public C43 DQI output and completed at 33.98149, below its 34.03312 exp-348 parent. Its exact candidate archive and limitations are recorded in [the exp-350 receipt](../evals/2026-12-31-exp350/candidate.json); it is not source-owned.
- Separate team ref 60762741 completed at 34.03343. Its description names a kozykappa public bundle, but its archive provenance is not recorded in this repo; see [the leaderboard snapshot](../evals/2026-12-31-exp350/leaderboard-after-60762741.json).
- The latest [leaderboard source scan](../literature/2026-12-31-leaderboard-source-scan.md) found no public kernel or model credibly tied to Entangled Team's 38.57265 result. Public notebook changes remain around 34.0335.
- Exp-349 screened 754 priced public PASS-tagged chemistry table/factorization records. None beat W82 or reached either Top-1 chemistry gate; W82 loader parts also tie per-slot static-Toffoli minima. See the [exp-349 receipt](../experiments/exp-349-chem-co-design/README.md).
- The 11:09 leaderboard refresh matched current top-ten member handles against the 100 newest linked public competition notebooks returned by Kaggle; none matched. Kaggle returned 100 items despite a requested page size of 200, so the scan does not rule out private or unindexed leader code. See the [live leaderboard receipt](../evals/2026-12-31-live-leaderboard-110955Z.json).
- Exp-352 rebuilt the pinned tracked DQI generator and found zero shared-control CCX factoring pairs, including an unbounded scan across disjoint gates. The current public V43 compiler output also reports zero DQI pairs and zero changed InvSqrt/Chemistry members; see the [exp-352 census](../experiments/exp-352-ccx-factor/README.md).
- The earlier 11:09:55 UTC full Kaggle CLI leaderboard snapshot had 6,152 rows: Entangled Team was rank 1 at 38.57265, while AnhBaChaCu was rank 624 at 34.03343 (ref 60762741). A newer submission scored 33.98149 and did not replace it; the 12:17:05 UTC refresh is linked below.
- Exp-353 screened the reversible BM phase-only route and direct PGZ Hankel solve. The optimistic BM estimate is 308,714T before reversal/workspace overhead; direct degree-35 PGZ elimination is 649,740T for the locator solve alone. Neither clears the 217,126T DQI gate; see the [resource receipt](../experiments/exp-353-dqi-algorithm-screen/README.md).
- Exp-354 screened a 64-bin linear seed plus one Newton correction for Invsqrt. The numerical residual fits the verifier; under the screened schoolbook implementation, the product/carry subtotal is at least 1,229T against a 1,106.55T arithmetic budget at Q=36, before QROM and cleanup. See the [resource receipt](../experiments/exp-354-invsqrt-newton-screen/README.md).
- Exp-355 priced a mapped 588-address W82 proxy across `lb=4..7`, `J=6..10`. No capacity-feasible cell clears the 5,965 total-angle-Toffoli gate; the best is 6,754T at 122 qubits. The fit was not run because the proxy failed the loader gate, and actual compact fitted words are not available. See the [exp-355 receipt](../experiments/exp-355-compact-shape-screen/README.md).
- Exp-356 closed the direct GF((2^6)^2) Karatsuba multiplier route: 45 bilinear terms per GF(2^12) product versus 42 in the tracked tensor, before basis conversion or cleanup. The call count was not measured because this construction loses per product. This does not rule out a different sub-42 tensor. See the [exp-356 receipt](../experiments/exp-356-composite-field-multiplier-screen/README.md).
- Exp-357 checked a Type-I normal-basis lead for GF(2^12). Its `2n−1=23` complexity is per output, not total tensor rank or Toffoli count; the literature's best-known symmetric bound remains 42, matching the tracked tensor. No sub-42 decomposition was derived. See the [exp-357 receipt](../experiments/exp-357-normal-basis-screen/README.md).
- The C43 notebook starts from a compiled `dqi.kmb` hash absent from the tracked generator tree, so its byte-window patch is not currently an end-to-end source-owned generator.
- Exp-136 (59271837) completed at 33.62172; exp-137 (59272114) completed at 33.62285. Both are public compiled-circuit archives, not eligible source-owned submissions.
- Exp-148 refreshed the live leaderboard and rechecked the current public-kernel index. The newest archive/refit notebooks reuse known DQI hashes; no public kernel from rank 1's members exposed a new VQCC decoder.
- Exp-154 terminalized the Goodpjw public archive at 33.62344; the chemistry micro-uplift was only +0.00003 over exp-151.
- Exp-155 screened the latest public kernels and staged archives. None provided a complete measured candidate above 33.62344; no submission was made.
- Exp-156 submitted the Arsen DQI `6faebf1c` replacement. It passed the official DQI verifier with zero observed errors but scored 33.62309, so exp-154 remains the baseline.
- Exp-157 screened six late 2026-12-04 public kernels. They were baseline reproductions, historical low-score artifacts, or micro changes with no material portfolio gain; no submission was made.
- Exp-158 screened the December QCC Circuit Atlas. The best 900-qubit static row is `bb9223cf385f`, but its public verifier cost is about 305.033B; no Atlas candidate clears the current baseline or source-owned gate.
- Submissions 59446241 and 59457888 are complete at 33.62516 and 33.62521 respectively; they are public compiled-circuit references, not source-owned eligibility evidence.
- The exp-350 public DQI manifest estimate is 305.017B, about 45.6% above the current 209.510B fixed-other-components tie gate; it remains a compiled public artifact, not a source-owned generator.
- Exp-145's newest public 33.62335 lead keeps the exact same DQI hash `3fb3bafb` and measured cost `306.423B`; its gain is chemistry weights only. See [exp-145](../experiments/exp-145/README.md).
- Exp-147 screened eight DQI-related notebooks; the only published source-built point was about Q=892 and 0.40M mean Toffolis, above the gate. See [exp-147](../experiments/exp-147/README.md).
- Recent bounded screens (exp-110 through exp-139) closed selector, rank, scan, and public-artifact leads without an admissible near-gate source construction.
- The 12:02 UTC audit found that the Alejandro Pacheco correction is already present on main and all six research branches; no cherry-pick was needed. See the [branch audit](../evals/2026-12-31-name-correction-branch-audit.json).
- The public-method scan found no disclosure of Entangled Team's circuit in discussions #771192, #772707, or #772899. Its Schur/Bézout and M15 zero-divisor leads remain public estimates, not verified leader evidence. See the [discussion scan](../log/2026-12-31-public-leader-method-scan-1146Z.md).
- Exp-358 found that LightningV08's public 266-gate KMB rewrite targets a different 900-qubit circuit and is not directly applicable to the pinned Q=897 generator. The optimistic total-score effect is about 0.0409%; the direct port is closed. See the [exp-358 receipt](../evals/2026-12-31-exp358-lightningv08-kmb-rewrite-screen.json).
- Exp-359 traced the public M15 zero-divisor concern against the pinned source. The active tail and cached-root paths use explicit zero-aware inverse flags and phase-aware cleanup; no matching unflagged path was found. This is a static audit, not a correctness proof or verifier run. See the [exp-359 receipt](../evals/2026-12-31-exp359-m15-zero-guard-audit.json).
- Exp-360 screened the public Bezout-Schur v16 manifest. It reports a 305.012B default-salt DQI cost and 29 fewer static Toffolis, while the pinned source already has a Bezout lookahead. The direct port misses the 209.510B gate and lacks multi-draw reliability evidence. See the [exp-360 receipt](../evals/2026-12-31-exp360-bezout-schur-public-gate.json).
- Exp-361 traced Exp-351's Schur identity to the active order-17, two-payload converter. The pinned reversible decoder already uses a phase-aware recursive lookahead at this dimension, while Exp-351 supplies no reversible W/H_Q map or cost delta. This is a closed feasibility screen pending a mapped, phase-correct circuit and a full-width mean-T result; it is not a proof against every Schur design. See the [exp-361 receipt](../evals/2026-12-31-exp361-schur-map-feasibility.json).
- Exp-362 refreshed the leaderboard and screened the latest public portfolio output. The account remains at 34.03343 and the leader at 38.57265; the inspected public assembly predicts 34.02427 and is marked not submit-worthy. No source-owned candidate surfaced. See the [live receipt](../evals/2026-12-31-live-leaderboard-125859Z.json) and [exp-362 receipt](../evals/2026-12-31-exp362-public-frontier-screen.json).
- Exp-363 found an exact public portfolio archive with an upstream score of 34.03347 and submitted it as ref 60772056. The first poll was PENDING; the score is not yet confirmed. DQI `0442e3c9` has one public 102,400-shot zero-error receipt but no private-salt robustness evidence. See the [exp-363 receipt](../evals/2026-12-31-exp363-public-portfolio-reproduction.json).
- The 12:17:05 UTC leaderboard refresh retains the best score 34.03343 at rank 643 / 6,152 ranked teams; the leader remains 38.57265. The CSV contains one unranked sample row. See the [receipt](../evals/2026-12-31-live-leaderboard-121705Z.json).
- Kaggle Models API searches for VQCC and DQI terms returned one negative-result FeMoCo factorization model with no circuit or score; the DQI-specific query returned none. See the [model scan](../log/2026-12-31-kaggle-model-scan-123330Z.md).

## Reopen conditions

1. A source-owned DQI design has a defensible resource estimate near 209.510B under the current fixed-other-components tie gate, including width, Toffolis, cleanup, and phase correctness; or
2. New primary evidence supplies a materially better source-level construction or a verified Top-1 candidate that can be independently attributed and rebuilt.

Then rebuild from source, run the official verifiers, record exact hashes and salts, compare the complete portfolio score, and only submit a distinct candidate with evidence of improvement.
