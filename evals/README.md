## 2027-01-02 17:54–18:08 UTC live frontier refresh

- The leaderboard moved from **793** to **794 / 6,302** while AnhBaChaCu stayed at **34.07063**; Entangled Team remains first at **38.59177**, a **4.52114** gap. Submission ref `60876679` was still PENDING with no score at the 18:08 UTC status check; its description's `34.07097` is not a scored result. See the [Exp-458 receipt](2027-01-02-exp458-public-frontier-refresh.json), [latest live snapshot](2027-01-02-live-leaderboard-180852Z.json), and [raw CSV](leaderboard-2027-01-02T180852Z.csv).
- The top 2–10 public-code refresh found no new reproducible high-score artifact. A separate reciprocal-inversion complexity note leaves the DQI route open pending an exact reversible schedule under budget. See [Exp-458](../experiments/exp-458-public-frontier-refresh/README.md) and the [literature note](../literature/2027-01-03-all-shift-reciprocal-complexity.md).

## 2027-01-02 17:18 UTC leaderboard and public frontier refresh

- Kaggle's full leaderboard places AnhBaChaCu at **775 / 6,301** with **34.07063**; Entangled Team remains first at **38.59177**, a **4.52114** gap. Refs `60858121` and `60856815` remain COMPLETE at `34.07063`. See the [receipt](2027-01-02-live-leaderboard-171848Z.json) and [raw CSV](leaderboard-2027-01-02T171828Z.csv).
- Exp-457 checked the 34.07082 phase-correction and InvSqrt/Chemistry optimizer leads. The DQI hash is the already rejected Exp-450 candidate; the optimizer keeps its baseline cost. No submission was made. See the [Exp-457 receipt](2027-01-02-exp457-public-frontier-refresh.json) and [experiment note](../experiments/exp-457-public-frontier-refresh/README.md).

## 2027-01-02 12:52 UTC leaderboard and submission refresh

- Kaggle CLI confirms refs `60858121` and `60856815` COMPLETE at `34.07063`. AnhBaChaCu is rank `678 / 6,281`; Entangled Team leads at `38.59177`, a `4.52114` gap. See the [leaderboard receipt](2027-01-02-live-leaderboard-1254Z.json), [raw CSV](leaderboard-2027-01-02T1254Z.csv), and [50-row submission snapshot](2027-01-02-live-submissions-1254Z.json).
- Exp-450 failed the robustness and mean-cost gates and was not submitted; see its [candidate receipt](2027-01-02-exp450-varianceofx-phase-correction.json).
- The V8 Adaptive V5 row at `34.07097` is not tied to the downloaded output archive. Its exact archive has one DQI value error reported by the public audit and a `34.01885823` fresh-verifier portfolio estimate; see [Exp-453](2027-01-02-exp453-v8-adaptive-v5.json).

## 2027-01-01 02:40:44 UTC leaderboard refresh

Kaggle CLI snapshot: AnhBaChaCu (17349145) is **622 / 6,190 ranked teams**
at **34.03373** (best submission 60788999, COMPLETE). Entangled Team leads
at **38.59177**, a **4.55804** gap. No new submission was made. See the
[receipt](2027-01-01-live-leaderboard-024044Z.json), [raw CSV](leaderboard-2027-01-01T024044Z.csv),
and [run log](../log/2027-01-01-leaderboard-024044Z.md).

## 2027-01-01 02:14:35 UTC leaderboard refresh

Kaggle CLI snapshot: AnhBaChaCu (17349145) is **603 / 6,190 ranked teams**
at **34.03373** (best submission 60788999, COMPLETE). Entangled Team leads
at **38.59177**, a **4.55804** gap. No new submission was made. See the
[receipt](2027-01-01-live-leaderboard-021435Z.json), [raw CSV](leaderboard-2027-01-01T021435Z.csv),
and [run log](../log/2027-01-01-leaderboard-021435Z.md).

## 2027-01-01 Q78 branch work through Exp-418

Exp-413 independently verifies selector-controlled L1 cleanup only at Q78/T3685.
Exp-416 independently passes the shared-base plus L0 and L1 S2 update at Q78/
13,375T across all 768 states, with zero mismatches and zero phase flips. Exp-415
passes p3 and p4 selective tails; Exp-418 composes them at Q78/12,552T, decoding
6/6 selected targets and preserving 762/762 off-branch states with zero phase
flips. Exp-414/417 confirm the p1/p2 pivot formulas but measure 17-wire
shortfalls for Exp-411's unconditional-HMR workspace. Exp-420 confirms p0
target decoding but measures the same 17-wire shortfall, with 367 off-branch
phase flips from the unconditional Exp-406 decoder. These are branch-local
results, not a complete BM decoder or submission candidate. See
[Exp-413](../experiments/exp-413-controlled-s2-shared-base/README.md),
[Exp-414](../experiments/exp-414-p1-bm-state-to-pivot-audit/README.md),
[Exp-415](../experiments/exp-415-selective-bm-decoder/README.md),
[Exp-416](../experiments/exp-416-l1-selector-schedule/README.md),
[Exp-417](../experiments/exp-417-p2-wrapper-workspace-audit/README.md),
[Exp-418](../experiments/exp-418-p3-p4-composed-selective-decoder/README.md), and
[Exp-420](../experiments/exp-420-p0-selective-workspace-audit/README.md).

## 2027-01-01 01:49:29 UTC leaderboard refresh

Kaggle CLI snapshot: AnhBaChaCu (17349145) is **582 / 6,189 ranked teams**
at **34.03373** (best submission 60788999, COMPLETE). Entangled Team leads
at **38.59177**, a **4.55804** gap. No new submission was made. See the
[receipt](2027-01-01-live-leaderboard-014929Z.json), [raw CSV](leaderboard-2027-01-01T014929Z.csv),
and [run log](../log/2027-01-01-exp413-exp414-leaderboard-014929Z.md).

## 2027-01-01 01:33:35 UTC leaderboard refresh

Kaggle CLI snapshot: AnhBaChaCu (**17349145**) is **573 / 6,189 ranked teams** at **34.03373** (best submission `60788999`). Entangled Team leads at **38.59177**, a **4.55804** gap. V43 Frontier+ remains COMPLETE. See the [receipt](2027-01-01-live-leaderboard-013335Z.json), [raw CSV](leaderboard-2027-01-01T013335Z.csv), and [run log](../log/2027-01-01-leaderboard-013335Z.md).

## 2027-01-01 01:17:01 UTC leaderboard refresh

Kaggle CLI snapshot: AnhBaChaCu (**17349145**) is **559 / 6,187 ranked teams** at **34.03373** (best submission `60788999`). Entangled Team leads at **38.59177**, a **4.55804** gap. V43 Frontier+ remains COMPLETE. See the [receipt](2027-01-01-live-leaderboard-011701Z.json), [raw CSV](leaderboard-2027-01-01T011701Z.csv), and [run log](../log/2027-01-01-leaderboard-011701Z.md).

## 2027-01-01 00:54:20 UTC leaderboard refresh

Kaggle CLI snapshot: AnhBaChaCu (**17349145**) is **543 / 6,184 ranked teams** at **34.03373** (best submission `60788999`). Entangled Team leads at **38.59177**, a **4.55804** gap. V43 Frontier+ remains COMPLETE. See the [receipt](2027-01-01-live-leaderboard-005420Z.json), [raw CSV](leaderboard-2027-01-01T005420Z.csv), and [run log](../log/2027-01-01-exp408-live-refresh.md).

## 2027-01-01 00:38:03 UTC leaderboard refresh

Kaggle CLI snapshot: AnhBaChaCu (**17349145**) is **531 / 6,184 ranked teams** at **34.03373** (best submission `60788999`). Entangled Team leads at **38.59177**, a **4.55804** gap. V43 Frontier+ remains COMPLETE. See the [receipt](2027-01-01-live-leaderboard-003803Z.json), [raw CSV](leaderboard-2027-01-01T003803Z.csv), and [run log](../log/2027-01-01-leaderboard-003803Z.md).

## 2027-01-01 00:00:54 UTC leaderboard refresh

Kaggle CLI snapshot: AnhBaChaCu (**17349145**) is **516 / 6,184 ranked teams** at **34.03373** (best submission `60788999`). Entangled Team remains first at **38.57265**, a **4.53892** gap. V43 Frontier+ is COMPLETE and is now the team best. See the [receipt](2027-01-01-live-leaderboard-000054Z.json), [raw CSV](leaderboard-2027-01-01T000054Z.csv), and [run log](../log/2027-01-01-leaderboard-000054Z.md).

## 2026-12-31 23:30:38 UTC leaderboard refresh

The latest Kaggle CLI snapshot places AnhBaChaCu (**17349145**) at **589 / 6,184 ranked teams** with the completed incumbent at **34.03365**. Entangled Team remains first at **38.57265**, a **4.53900** gap. V43 Frontier+ ref `60788999` is pending. See the [receipt](2026-12-31-live-leaderboard-233038Z.json), [raw CSV](leaderboard-2026-12-31T233038Z.csv), and [run log](../log/2026-12-31-leaderboard-233038Z.md).

## 2026-12-31 23:23 UTC Exp-402 submission

V43 Frontier+ was submitted as ref `60788999` and is still PENDING. Its local default estimate is **34.03364060**; the source notebook estimates **34.03376179** on the public component score. No official score is claimed yet. See the [receipt](2026-12-31-exp402-v43-frontier-plus.json), [experiment note](../experiments/exp-402-v43-frontier-plus/README.md), and [submission log](../log/2026-12-31-exp402-v43-frontier-plus.md).

## 2026-12-31–2027-01-01 DQI encoder experiments

Exp-393/400/401 now have separate Q=78 branch-domain circuits for all seven BM cases; Exp-401 only claims behavior on its selected branch, and the circuits are not composed into one encoder. Exp-398/399 stream through two symbols at Q=77 and 292 static T. Exp-403 measures the complete S2 update only on old L=0 at Q=78 and 351 static T. Exp-405 adds separate old-L=1 (Q=78, 790 T) and old-L=2 (Q=77, 472 T) S2 updates, but no universal selector; S3 remains pending. Exp-404 found that every branch source rebuilds the pivot-ratio prefix and Exp-401 lacks a q=0-safe extension, so the seven standalone screens cannot simply be concatenated. Exp-406 measures a Q=78 pivot-code-to-input decoder at 2,734 static T and checks the BM-state-to-pivot formulas on 768 samples. Exp-407/408/410 implement p3/p4/p0 branch stages and Exp-412 relocates p3/p4 flags. The decoder still cannot run globally after a single branch stage without breaking off-branch identity and phase. These are intermediate circuits, not a complete DQI candidate. See the [progress log](../log/2026-12-31-dqi-encoder-progress.md), [Exp-393/400](../experiments/exp-393-dqi-state-oracle/README.md), [Exp-401](../experiments/exp-401-p0-qnonzero/README.md), [Exp-398](../experiments/exp-398-bm-streaming-schedule/README.md), [Exp-399](../experiments/exp-399-bm-streaming-second-step/README.md), [Exp-403](../experiments/exp-403-bm-streaming-third-step/README.md), [Exp-404](../experiments/exp-404-bm-branch-composition/README.md), [Exp-405](../experiments/exp-405-bm-streaming-third-branches/README.md), and [Exp-406](../experiments/exp-406-pivot-code-decoder/README.md).

Exp-407 implements the reversible p=3 BM-state-to-pivot-code branch at 24 static paid Toffolis and 76 active qubits within a 78-qubit reserved budget. Exp-408 implements p=4 at 25 static paid Toffolis and 78 qubits. Exp-412 moves the flags into Exp-406's decoder slots: p3 uses Q78/48 T and p4 Q78/49 T; each preserves all checked off-branch BM states and has zero phase flips. See [Exp-407](../experiments/exp-407-bm-state-to-pivot-stage/README.md), [Exp-408](../experiments/exp-408-p4-bm-state-to-pivot-stage/README.md), and [Exp-412](../experiments/exp-412-p3-p4-flag-relocation/README.md).

Exp-410 implements the p=0 intermediate branch stage at Q78 and 1,393 static paid Toffolis. It matches 14 p=0 states and preserves the other 754 checked BM states exactly, with zero phase flips. A target-only composition through Exp-406 round-trips all 14 p=0 inputs, clears all added wires, and has zero phase flips at Q78; it makes no off-branch claim after the unconditional decoder. p=0 outputs flags 000; Exp-412 relocates p=3/p=4 flags, but the global decoder still breaks off-branch identity and phase. p=1/p=2 and full composition remain open. See [Exp-410](../experiments/exp-410-p0-bm-state-to-pivot-stage/README.md).

Exp-412 also appends Exp-406 after the p3/p4 stage-plus-adapter. The target states decode correctly (4/4, 2/2) at Q78 with 0 target phase flips, but off-branch identity is 0/764 and 0/766 and each run has 386 off-branch phase flips. A branch-selective decoder remains open; no complete BM decoder or encoder is claimed.

## 2027-01-01 Exp-409 S2 composition audit

Across 768 prefixes, the naive L0→L1→L2 suffix composition mismatched all 768 and had 240 phase flips. The standalone L1/L2 suffixes also changed off-branch states and produced 122/133 off-branch phase flips. Their streamed inverse uses HMR on `last`, so unconditional cleanup cannot preserve the other branches. A selector-controlled implementation is still open; this audit does not prove a Q78 solution impossible. See [Exp-409](../experiments/exp-409-bm-s2-composition-audit/README.md) and its [receipt](../experiments/exp-409-bm-s2-composition-audit/result.json).

## 2027-01-01 Exp-411 controlled HMR round trip

Exp-411 wraps the 12-bit streamed inverse and reverse behind a quantum selector. It passes all 4,096 computational-basis inputs for both selector values at Q40 and 3,334 static paid Toffolis, with clean workspace and zero phase flips. The simulator cannot prepare selector superpositions, so coherence is argued for this wrapper structure but not directly measured. This is a primitive probe, not the full L1/L2 S2 suffix. See [Exp-411](../experiments/exp-411-controlled-hmr-feasibility/README.md) and its [receipt](../experiments/exp-411-controlled-hmr-feasibility/result.json).

## 2026-12-31 22:54:29 UTC leaderboard refresh

Exp-364 ref `60773620` remains COMPLETE at **34.03365**. The latest Kaggle CLI snapshot places AnhBaChaCu (**17349145**) at **576 / 6,184 ranked teams**; Entangled Team remains first at **38.57265**, a **4.53900** gap. No new submission beat the team best. See the [snapshot receipt](2026-12-31-live-leaderboard-225429Z.json), [raw CSV](leaderboard-2026-12-31T225429Z.csv), and [run log](../log/2026-12-31-leaderboard-225429Z.md).
# Evaluation snapshots

This directory separates local verifier estimates from Kaggle results.

## 2026-12-31 21:11:43 UTC leaderboard refresh

Exp-364 ref `60773620` remains COMPLETE at **34.03365**. The full Kaggle CLI snapshot places AnhBaChaCu (**17349145**) at **541 / 6,180 ranked teams**; Entangled Team remains first at **38.57265**, a **4.53900** gap. No new submission beat the team best. See the [snapshot receipt](2026-12-31-live-leaderboard-211143Z.json), [raw CSV](leaderboard-2026-12-31T211143Z.csv), and [run log](../log/2026-12-31-leaderboard-211143Z.md).

## 2026-12-31 Exp-389 ranks 2–10 public-source refresh

The 20:21:18 UTC snapshot records ranks 2–10. Refreshing 87 kernels, dataset, and model owner listings found zero new or updated artifacts compared with Exp-376/377. The only relevant sources remain the old rank-6 and rank-9 milestones. See the [Exp-389 receipt](../experiments/exp-389-rank2-10-public-refresh/eval_receipt.json), [audit](../experiments/exp-389-rank2-10-public-refresh/README.md), and [run log](../experiments/exp-389-rank2-10-public-refresh/run.log).

## 2026-12-31 Exp-390 four-symbol BM prefix screen

The exact DQI prefix check rejects dropping backup polynomial B: two prefixes with the same C, L, shift, and last discrepancy produce different next discrepancies for the same symbol. A 48-bit history code fits at Q=878, but it is not a BM-state transition and shows no gate savings. See the [Exp-390 receipt](2026-12-31-exp390-bm-prefix-extension.json) and [experiment](../experiments/exp-390-bm-prefix-extension/README.md).

## 2026-12-31 Exp-391 complete BM-state injectivity

An explicit seven-branch inverse reconstructs the four input symbols from the complete BM state after four steps. It proves the state map is injective over characteristic-two fields and establishes an in-place storage floor of **Q=870**, leaving 30 qubits below the cap. The implementation screen exhaustively checks all **69,904** prefixes over GF(2), GF(4), GF(8), and GF(16), plus **65,545** deterministic GF(2^12) prefixes. No reversible circuit or gate-cost reduction has been built. See the [experiment](../experiments/exp-391-bm-state-injectivity/README.md) and [result](../experiments/exp-391-bm-state-injectivity/result.json).

## 2026-12-31 Exp-392 BM state encoder resource screen

Existing Kickmix primitives measure 42T per field product, 66T per inverse, 21T per zero-flag compute, and 45T per inverse erasure. A rough four-symbol arithmetic subtotal is 618T before separate cleanup, or 837T if three inverse outputs and four predicate flags are each erased separately. The existing exact prefix codec uses 38 extra qubits, above the 30-qubit allowance. No four-symbol state encoder or impossibility proof was produced; these counts are planning estimates, not an encoder cost or score result. See the [experiment](../experiments/exp-392-dqi-state-encoder-resource-screen/README.md) and [receipt](2026-12-31-exp392-dqi-state-encoder-resource-screen.json).


## 2026-12-31 Exp-387 InvSqrt guard lifetime

The exact Step-A check covers 3,133,452 legal inputs. Both guard bits remain nonzero and neither is an affine function of the stable Step-B data, so a free CNOT/X cleanup cannot release the extra width. See the [experiment](../experiments/exp-387-invsqrt-gA2-width-coSchedule/README.md) and [result](../experiments/exp-387-invsqrt-gA2-width-coSchedule/result.json).

## 2026-12-31 19:33:40 UTC leaderboard

Exp-364 ref `60773620` remains COMPLETE at **34.03365**. The latest Kaggle CLI snapshot places AnhBaChaCu (**17349145**) at **520 / 6,178 ranked teams**; Entangled Team leads at **38.57265**, a **4.53900** gap. See the [leaderboard receipt](2026-12-31-live-leaderboard-193340Z.json), [raw CSV](leaderboard-2026-12-31T193340Z.csv), and [run log](../log/2026-12-31-leaderboard-193340Z.md).

## 2026-12-31 18:39:00 UTC leaderboard

Exp-364 ref `60773620` remains COMPLETE at **34.03365**. The latest Kaggle CLI snapshot places AnhBaChaCu (**17349145**) at **505 / 6,174 ranked teams**; Entangled Team leads at **38.57265**, a **4.53900** gap. See the [leaderboard receipt](2026-12-31-live-leaderboard-183900Z.json), [raw CSV](leaderboard-2026-12-31T183900Z.csv), and [run log](../log/2026-12-31-leaderboard-183900Z.md).

## 2026-12-31 18:00:03 UTC leaderboard

Exp-364 ref `60773620` remains COMPLETE at **34.03365**. This earlier Kaggle CLI snapshot placed AnhBaChaCu (**17349145**) at **500 / 6,173 ranked teams**; Entangled Team led at **38.57265**, a **4.53900** gap. See the [leaderboard receipt](2026-12-31-live-leaderboard-180003Z.json), [raw CSV](leaderboard-2026-12-31T180003Z.csv), and [run log](../log/2026-12-31-leaderboard-180003Z.md).

## 2026-12-31 exp-371 public search of the leading team

The current leaderboard has one team above 38. Owner-filtered Kaggle CLI searches found no current-score public kernel or model for the five members; the only relevant public artifact is a Tony Li bundle labeled **32.85306**, below our 34.03365 reference, and its saved log has no official verifier result. See the [audit](../experiments/exp-371-current-top-team-public-artifact-search/audit.md), [receipt](../experiments/exp-371-current-top-team-public-artifact-search/eval_receipt.json), and [run log](../log/2026-12-31-exp371-current-top-team-public-artifact-search.md).

## 2026-12-31 exp-376 public search of the rank-2 team

Kaggle CLI identifies Cong Lu (`congluml`) at rank 2 with **37.68415**, but owner-filtered kernel, dataset, and model queries returned no public artifacts. No source could be inspected or verified. See the [audit](../experiments/exp-376-cong-lu-public-artifact-search/audit.md), [receipt](../experiments/exp-376-cong-lu-public-artifact-search/eval_receipt.json), and [run log](../log/2026-12-31-exp376-cong-lu-public-artifact-search.md).

## 2026-12-31 exp-377 public search of ranks 3–10

Owner-filtered Kaggle CLI checks covered 28 usernames from ranks 3–10. Two older milestone artifacts surfaced at ranks 6 and 9; neither matches its team's current score, and no output archive was fetched. The other 26 owners had no VQCC-related public artifact. See the [audit](../experiments/exp-377-ranks3-10-public-artifact-search/audit.md), [receipt](../experiments/exp-377-ranks3-10-public-artifact-search/eval_receipt.json), and [run log](../log/2026-12-31-exp377-ranks3-10-public-artifact-search.md).

## 2026-12-31 17:51:57 UTC leaderboard

Exp-364 ref `60773620` remains COMPLETE at **34.03365**. The latest Kaggle CLI snapshot places AnhBaChaCu (**17349145**) at **499 / 6,172 ranked teams**; Entangled Team leads at **38.57265**, a **4.53900** gap. See the [leaderboard receipt](2026-12-31-live-leaderboard-175157Z.json), [raw CSV](leaderboard-2026-12-31T175157Z.csv), and [run log](../log/2026-12-31-leaderboard-175157Z.md).

## 2026-12-31 exp-370 DQI partial prefix interface

Omitting the recoverable 12-bit last discrepancy reduces the two-symbol prefix interface to **899 qubits** and **251 paid Toffolis**. The other 28 output bits match the BM reference on 64 cases, and forward/inverse cleanup and phase checks pass. This is not a full 70-symbol recurrence or decoder. See the [receipt](2026-12-31-exp370-dqi-prefix-no-lastdisc.json), [experiment](../experiments/exp-370-dqi-prefix-no-lastdisc/README.md), and [run log](../log/2026-12-31-exp370-dqi-prefix-no-lastdisc.md).

## 2026-12-31 exp-373 DQI three-symbol partial prefix

The partial three-symbol BM interface reaches **Q=900** with **695 paid Toffolis**. Its 28 retained bits match 64 reference cases and pass forward/inverse cleanup and phase checks; `C3` and last discrepancy are omitted. It does not establish the full recurrence or decoder. See the [receipt](2026-12-31-exp373-dqi-prefix-three-no-disc.json), [experiment](../experiments/exp-373-dqi-prefix-three-no-disc/README.md), and [run log](../log/2026-12-31-exp373-dqi-prefix-three-no-disc.md).

## 2026-12-31 exp-375 complete four-symbol state floor

The complete BM continuation state after four symbols needs 78 output bits. Together with the 840-bit live syndrome bank, the persistent interface floor is **Q=918**, 18 over the cap before scratch. The packed state passes 64 deterministic checks, and an exhaustive 256-prefix check confirms the coefficient bounds and that `B1` is needed for continuation; no native circuit was synthesized. See the [receipt](2026-12-31-exp375-dqi-prefix-four-complete-state.json), [experiment](../experiments/exp-375-dqi-prefix-four-complete-state/README.md), and [run log](../log/2026-12-31-exp375-dqi-prefix-four-complete-state.md).

## 2026-12-31 exp-379 DQI in-place two-symbol code

The reversible pair code `(S0,S1/S0)` for nonzero `S0`, otherwise `(0,S1)`, determines the full two-symbol BM state and restores the four-word prefix after inverse. The native prototype passes 64 deterministic and 16 exhaustive GF(4) pair cases with clean scratch and zero phase flips at **Q=86**, **237 paid Toffolis**. Full four-symbol state compression is not yet proved. See the [receipt](2026-12-31-exp379-dqi-inplace-prefix-code.json), [experiment](../experiments/exp-379-dqi-inplace-prefix-code/README.md), and [run log](../log/2026-12-31-exp379-dqi-inplace-prefix-code.md).

## 2026-12-31 exp-381 DQI in-place three-symbol code

Keeping `S2` as a 12-bit residual extends the reversible code to `(S0,S1/S0,S2)` (or `(0,S1,S2)` when `S0=0`). The code determines the complete BM state after three symbols and reverses exactly. All 64 GF(4) model cases and 64 deterministic GF(2^12) native cases pass; encode/decode cleanup is clean with zero phase flips. The encode uses **Q=74** and **237 paid Toffolis**. No four-symbol codec or future-state sufficiency is claimed. See the [receipt](2026-12-31-exp381-dqi-inplace-prefix3-code.json), [experiment](../experiments/exp-381-dqi-inplace-prefix3-code/README.md), and [run log](../log/2026-12-31-exp381-dqi-inplace-prefix3-code.md).

## 2026-12-31 exp-382 public discussion leads

Recent Kaggle discussions confirm the public **34.03365** frontier and expose a chemistry search workflow plus an unvalidated DQI zero-divisor hypothesis. The local circuit audit shows the zero divisors belong to dual-number product kernels, not true `GF(2^24)` field multipliers; the cited discussion does not identify the failing operation. No score-winning circuit or candidate submission was found. See the [audit](../experiments/exp-382-public-discussion-leads/audit.md), [receipt](../experiments/exp-382-public-discussion-leads/eval_receipt.json), and [run log](../log/2026-12-31-exp382-public-discussion-leads.md).

## 2026-12-31 exp-383 Chemistry slot 7 shared ANF basis

Exact 46-input ANFs for the 143 high-only products span **247 nonlinear monomials**. The optimistic direct basis costs **590 CCX** versus the 239-CCX parent and requires 247 dedicated live wires, so this construction is a no-go. Affine-product synthesis and liveness-aware circuits are not ruled out. See the [receipt](2026-12-31-exp383-chem-slot7-shared-anf.json), [experiment](../experiments/exp-383-chem-slot7-shared-anf/README.md), and [run log](../log/2026-12-31-exp383-chem-slot7-shared-anf.md).

## 2026-12-31 exp-384 DQI four-symbol prefix transition

The reversible four-symbol code round-trips at **Q=86** and **237 paid Toffolis**, and a classical one-step BM transition matches 256 exhaustive GF(4) and 64 deterministic GF(2^12) cases. It preserves all 48 input bits and does not compile the BM-state transition; the codec alone leaves only 22 qubits beside the 840-qubit syndrome bank. See the [receipt](2026-12-31-exp384-dqi-prefix4-transition.json), [experiment](../experiments/exp-384-dqi-prefix4-transition/README.md), and [run log](../log/2026-12-31-exp384-dqi-prefix4-transition.md).

## 2026-12-31 exp-385 Chemistry slot 7 affine basis screen

The existing 143 high-only and 239 total CCX product functions have full replay-domain rank modulo affine inputs, so CNOT-only combinations cannot reduce the current set. Only 12 of the high-only functions lie in the one-layer affine-product span. Redesigned cascades remain open. See the [receipt](2026-12-31-exp385-chem-slot7-affine-basis.json), [experiment](../experiments/exp-385-chem-slot7-affine-basis/README.md), and [run log](../log/2026-12-31-exp385-chem-slot7-affine-basis.md).

## 2026-12-31 exp-386 InvSqrt two-bit Step-A guard

The local source-generated `gA=2` build saves 10 static Toffolis but adds one qubit, worsening cost by **690.55**. Exact rewrite and sampled boundary-aware phase checks pass, but this is not a full official verifier run. See the [receipt](2026-12-31-exp386-invsqrt-ga2-screen.json), [experiment](../experiments/exp-386-invsqrt-structural-screen/README.md), and [run log](../log/2026-12-31-exp386-invsqrt-ga2-screen.md).

## 2026-12-31 exp-378 public code sweep

Recent and score-sorted public-code searches found no saved candidate leaderboard result above the team reference. The closest is Moranzavdi's local default-sample 34.03356888, below 34.03365; other logs are incomplete or lower. Raw notebook snapshots have unconfirmed individual licenses and remain excluded from the public Git package. See the [audit](../experiments/exp-378-kaggle-public-code-sweep/audit.md), [receipt](../experiments/exp-378-kaggle-public-code-sweep/eval_receipt.json), and [run log](../log/2026-12-31-exp378-kaggle-public-code-sweep.md).

## 2026-12-31 exp-367 DQI two-symbol prefix

The 40-bit two-symbol prefix state matches the BM reference on 64 cases and passes forward/inverse cleanup and phase checks, but uses **911 qubits**, 11 above the cap. It does not build the full recurrence, locator, or frame. See the [receipt](2026-12-31-exp367-dqi-prefix-prototype.json), [experiment](../experiments/exp-367-dqi-prefix-prototype/README.md), and [run log](../log/2026-12-31-exp367-dqi-prefix-prototype.md).

## 2026-12-31 exp-368 Chemistry slot-7 screen

The exact high-function reuse test finds 143 distinct high-only Boolean functions and zero repeated or already-live products. The baseline and emitted same-count candidate both remain 239 static Toffolis at 128 qubits, with exact two-pass phase/scratch replay. See the [receipt](2026-12-31-exp368-chem-slot7-staged-cache.json), [experiment](../experiments/exp-368-chem-slot7-staged-cache/README.md), and [run log](../log/2026-12-31-exp368-chem-slot7-staged-cache.md).

## 2026-12-31 exp-369 DQI controlled-product audit

Xudong Zhang's public 75-controlled / 63-free CCX measurement is real, but the “free multiply + 2 CCZ” improvement is only a scenario with no reversible construction. Our decoder already uses a 42-CCX GF(2^12) multiplier; the naïve unconditional substitution fails at `F=0`, where CCZ cannot correct the value bit. Other measurement-assisted identities remain open. See the [receipt](2026-12-31-exp369-dqi-controlled-product-audit.json), [experiment note](../experiments/exp-369-dqi-controlled-product-audit/audit.md), and [run log](../log/2026-12-31-exp369-dqi-controlled-product-audit.md).

## 2026-12-31 exp-372 Chemistry slot-7 factoring screen

The exact common-control identity `a*b XOR a*c = a*(b XOR c)` has zero eligible pairs in slot 7's phase-free segments, so it saves no Toffolis. Broader affine bases and multi-gate resynthesis remain untested. See the [receipt](2026-12-31-exp372-chem-common-factor-slot7.json), [experiment](../experiments/exp-372-chem-common-factor-slot7/README.md), and [run log](../log/2026-12-31-exp372-chem-common-factor-slot7.md).

## 2026-12-31 exp-374 W82 exact-reuse family screen

Across all 15 W82 loaders and the full 1,219-address forward/reverse domain, every high-only function is distinct and none matches a currently live product. Exact reuse saves **0 CCX**. The measured archive sums to 3,220 static Toffolis, while exp-349's public family metric reports 3,188; both are preserved in the receipt. Even against the measured archive, the Chemistry gate needs about 1,009 saved CCX. See the [receipt](2026-12-31-exp374-chem-all-slot-high-cache.json), [experiment](../experiments/exp-374-chem-all-slot-high-cache/README.md), and [run log](../log/2026-12-31-exp374-chem-all-slot-high-cache.md).

## 2026-12-31 exp-380 cross-slot Chemistry cache screen

Five exact functions recur across W82 slots (13 theoretical saved CCX if one cache could persist), but the official verifier runs each of the 15 KMB members after `sim.clear_for_shot()`. Safe cross-slot reuse is **0 CCX**. The verifier source and its hash are in the receipt; the theoretical ceiling is also far below the 1,009-gate family threshold. See the [receipt](2026-12-31-exp380-chem-cross-slot-cache.json), [experiment](../experiments/exp-380-chem-cross-slot-cache/README.md), and [run log](../log/2026-12-31-exp380-chem-cross-slot-cache.md).

## 2026-12-31 17:13:34 UTC leaderboard

Exp-364 ref `60773620` remains COMPLETE at **34.03365**. This Kaggle CLI snapshot placed AnhBaChaCu (**17349145**) at **488 / 6,170 ranked teams**; Entangled Team led at **38.57265**, a **4.53900** gap. See the [leaderboard receipt](2026-12-31-live-leaderboard-171334Z.json), [raw CSV](leaderboard-2026-12-31T171334Z.csv), and [run log](../log/2026-12-31-leaderboard-171334Z.md).

## 2026-12-31 15:56:09 UTC leaderboard

Exp-364 ref `60773620` remains COMPLETE at **34.03365**. The latest public-board snapshot places AnhBaChaCu (**17349145**) at **469 / 6,163 ranked teams**; Entangled Team leads at **38.57265**, a **4.53900** gap. See the [leaderboard receipt](2026-12-31-live-leaderboard-155609Z.json), [raw CSV](leaderboard-2026-12-31T155609Z.csv), and [run log](../log/2026-12-31-leaderboard-155609Z.md).

## 2026-12-31 15:44 UTC completed public kernel outputs

Four completed kernel outputs did not produce a score improvement over exp-364 ref `60773620` at **34.03365**. Two archive hashes match existing scored submissions, one local estimate is lower, and one fork has no new archive. See the [output audit](2026-12-31-public-kernel-output-audit-154446Z.json) and [research note](../literature/2026-12-31-completed-kernel-output-audit-154446Z.md).

## 2026-12-31 15:30:40 UTC leaderboard

Exp-364 ref `60773620` remains COMPLETE at **34.03365**. The latest public-board snapshot places AnhBaChaCu (**17349145**) at **465 / 6,163 ranked teams**; Entangled Team leads at **38.57265**, a **4.53900** gap. See the [leaderboard receipt](2026-12-31-live-leaderboard-153040Z.json), [raw CSV](leaderboard-2026-12-31T153040Z.csv), and [run log](../log/2026-12-31-leaderboard-153040Z.md).

## 2026-12-31 14:59:49 UTC leaderboard and exp-364 result

Exp-364 ref `60773620` is COMPLETE at **34.03365**. The matching public-board snapshot places team AnhBaChaCu (**17349145**) at **462 / 6,161 ranked teams**; Entangled Team leads at **38.57265**, a **4.53900** gap. See the [final score receipt](2026-12-31-exp364-final-score.json), [leaderboard receipt](2026-12-31-live-leaderboard-145949Z.json), [raw CSV](leaderboard-2026-12-31T145949Z.csv), and [run log](../log/2026-12-31-exp364-final-score.md).

Exp-365 audited the missing reversible `S↔(D,H)` prefix between public PRs #246 and #247. A sampled classical `(D,N)↔(D,H)` bijection round-trips 64 legal cases and one invalid case, but no KMB is synthesized. The variable-polynomial inverse and validity guard remain unsynthesized; direct inverse materialization exceeds the 60-qubit workspace cap. The exact Kaye–Zalka adaptation with full payload is screened at `1,095 + H` qubits, above the 900-qubit cap. See the [feasibility receipt](2026-12-31-exp365-dqi-halfbezout-bridge.json), [experiment](../experiments/exp-365-dqi-halfbezout-bridge/README.md), and [run log](../log/2026-12-31-exp365-dqi-halfbezout-bridge.md).

## 2026-12-31 name-correction branch audit

All seven current remote branches already contain the requested 38-row
correction for team 17191692, and none contains a stale leaderboard row. No
cherry-pick or branch update was needed. See the [branch audit](2026-12-31-name-correction-branch-audit.json)
and [run log](../log/2026-12-31-name-correction-branch-audit.md).

## 2026-12-31 DQI source screens

- Exp-358 closes the direct LightningV08 KMB rewrite port because its reset-specific block layout does not match the pinned generator. See the [receipt](2026-12-31-exp358-lightningv08-kmb-rewrite-screen.json) and [experiment](../experiments/exp-358-lightningv08-kmb-rewrite-screen/README.md).
- Exp-359 finds explicit zero-aware inversion flags in the active tail and cached-root paths. This is a static source audit, not a correctness proof. See the [receipt](2026-12-31-exp359-m15-zero-guard-audit.json) and [experiment](../experiments/exp-359-m15-zero-guard-audit/README.md).
- Exp-360 closes the direct Bezout-Schur port: the public v16 manifest reports only 29 fewer static Toffolis and a default-salt cost above the tie gate. See the [receipt](2026-12-31-exp360-bezout-schur-public-gate.json) and [experiment](../experiments/exp-360-bezout-schur-public-gate/README.md).
- Exp-361 confirms the active Schur-sized solve is order 17 with two payloads, but finds no reversible W/H_Q map or resource delta beyond the pinned lookahead Euclid path. See the [receipt](2026-12-31-exp361-schur-map-feasibility.json) and [experiment](../experiments/exp-361-schur-map-feasibility/README.md).

## 2026-12-31 12:17:05 UTC leaderboard refresh

AnhBaChaCu remains at **34.03343**, now rank **643 / 6,152 ranked teams**; Entangled Team remains first at **38.57265**. The raw CSV has one extra unranked sample row. See the [receipt](2026-12-31-live-leaderboard-121705Z.json), [raw CSV](leaderboard-2026-12-31T121705Z.csv), and [run log](../log/2026-12-31-live-leaderboard-121705Z.md).

## 2026-12-31 12:58:59 UTC leaderboard refresh

AnhBaChaCu remains at **34.03343**, now rank **656 / 6,157 ranked teams**; Entangled Team remains first at **38.57265**. The CSV has one unranked sample row. Exp-362 screened the newest public portfolio outputs and found one marginal 34.03347 archive; exp-363 records its account submission. See the [receipt](2026-12-31-live-leaderboard-125859Z.json), [raw CSV](leaderboard-2026-12-31T125859Z.csv), [public scan receipt](2026-12-31-exp362-public-frontier-screen.json), and [run log](../log/2026-12-31-exp362-public-frontier-screen.md).

Exp-363 submitted the exact byte-pinned public 34.03347 archive as ref `60772056`; its final result is recorded in the experiment. Exp-364 ref `60773620` now holds the latest confirmed team score at 34.03365. See the [exp-363 submission receipt](2026-12-31-exp363-public-portfolio-reproduction.json), [exp-364 submission-time receipt](2026-12-31-exp364-avazaku-v4-cx-clean.json), and [exp-364 final score receipt](2026-12-31-exp364-final-score.json).

## 2026-12-22 benign InvSqrt/Chemistry result

[Exp-308](2026-12-22-exp308/remote_status.json) is COMPLETE at **33.81236**, submission **60284485**. The [post-result leaderboard](2026-12-22-exp308/leaderboard_after_result.json) places team ID17349145 at **228/5426**. [V11 full validation](2026-12-22-exp308/full_validation.json) binds both independent local 200,540,928-shot PASS checks to the submitted archive; these are not inferred from the server score. [Exp-302's full validation](2026-12-22-exp302/completed_validation.json) records the verified fallback. Other new screens are in the dated exp-309/310/311 directories.

## 2026-12-07 exp-158 Atlas screen — queue closed

- The live snapshot has rank 1 at `35.36103`; our completed best is submission `59457888` at `33.62521`.
- The downloaded Atlas contains 117 DQI rows; the best 900-qubit public candidate is still around `305.03B` verifier cost.
- No candidate reaches the derived `253.390B` source-owned tie gate, so no new archive was submitted. See [the receipt](2026-12-07-exp158-atlas-screen.json), [experiment](../experiments/exp-158/README.md), and [live snapshot](leaderboard-2026-12-06-live.csv).

## 2026-12-03 exp-148 live refresh — queue closed

- Kaggle CLI currently reports rank 1 at `35.26648`, rank 2 at `35.03188`, and Accelra's terminal best at `33.62285`.
- The refreshed fixed-component tie calculation gives a derived source-owned DQI target of `253,390,350,619.138` (`266,619.833` mean Toffolis at Q=890 with fixed repetition factor).
- The cheapest public DQI remains `305,027,519,333.882`, or `20.38%` above that target. No complete source-owned decoder was found; no submission was made. See [the receipt](2026-12-03-exp148-live-refresh.json) and [live snapshot](leaderboard-2026-12-03-live.csv).

## 2026-12-03 exp-143 Apache public-circuit dataset — closed no-go

- `manwithacat/vqcc-apache-public-circuits` was screened from its manifest and helper without downloading or executing the 10,469 circuit payload files.
- The best DQI is `305.022B`, while the derived source-owned tie gate in that historical audit was `255.525B` (`19.3707%` lower).
- The helper's `33.62317` geometric mean is a local projection, not a Kaggle score. No archive was built or submitted. See [the receipt](2026-12-03-exp143-apache-dataset-audit.json) and [experiment notes](../experiments/exp-143/README.md).

## 2026-12-03 exp-139 frontier refresh — closed no-go

- The terminal leaderboard snapshot has 4,104 ranked teams: rank 1 is 35.16799, rank 2 is 35.03188, and Accelra is rank 94 at 33.62285.
- Submissions 59272114 and 59271837 are terminal at 33.62285 and 33.62172.
- The refreshed public manifest has 166 DQI rows; its cheapest DQI is 305,027,519,333.88.
- Rescaling exp-120's fixed-component tie gate to that historical leader gives a derived target of 255,525,221,514.835; this is not a measured leader DQI cost.
- No new source-owned decoder was found, so no new submission was made. See the receipt, experiment, and leaderboard snapshot in this directory.

## 2026-11-26 exp-077 phase-product rank screen — no-go

- The experiment built the older `pro_q2_897` source variant, not exp-074's
  active DQI generator. It measured Q=897 and 440,632.83 mean Toffolis versus
  exp-074's Q=900 and 316,131.22. The default-hash verifier run also had one
  phase error; a second seed had none. No candidate was submitted. See the
  [evaluation](2026-11-26-exp077-phase-product-rank99.json),
  [experiment](../experiments/exp-077/README.md), and
  [run log](../log/2026-11-26-exp077-phase-product-rank99.md).

## 2026-11-26 DQI source stage profile

- Exact source assembly totals `318,972` static Toffoli-like gates. The largest
  stage is `decoder_return` at `109,515`; the four D16 substitutions total only
  `850`. A follow-up safe cancellation scan found no identical CCX/CCZ pairs,
  closing the generic peephole screen. Any next candidate needs an
  algorithm-level rewrite with a credible path to `37,346` mean-T savings at
  the current exp-082 tie gate.
  This is analysis, not a candidate. See the
  [receipt](2026-11-26-dqi-stage-profile.json) and
  [log](../log/2026-11-26-dqi-stage-profile.md).

## 2026-11-26 BM score gates

- The published 440,000-Toffoli BM circuit misses the current `R × Q² × T`
  rank-1 tie gate by `6.50×`. A second screen finds that the straightforward
  packed-state layout retaining the syndrome bank already costs `1.297×` the
  tie gate before omitted work; the direct packed-state feedback is not a
  degree-5 GF(2) function at prefix 12 either. Continue only if an in-place
  block/Hankel update can reuse that bank. See the
  [evaluation](2026-11-26-bm-published-cost-gate.json) and
  [run log](../log/2026-11-26-bm-published-cost-gate.md).

## 2026-11-26 BM block/Hankel screen — closed 2026-11-27

- The triangular H70 primitive passes a seeded forward/inverse check at
  `30,492T` round trip, but it is not the full key-equation matrix. Dense
  Gaussian elimination at degree 35 costs at least `926,100T` before
  inversions, phase, and cleanup. A primary-source implementation of the exact
  decoder is complete at `442,397T`, `Q=1,837`, or `9.17×` the eligible `Q²T`
  gate; close the direct route and reopen only with a complete adapted schedule
  below the gate. See the
  [evaluation](2026-11-26-bm-block-hankel-screen.json),
  [exp-045 notes](../experiments/exp-045/README.md), and
  [run log](../log/2026-11-26-bm-block-hankel-screen.md), plus the
  [primary-source cost note](../literature/papers/lit-reversible-bm-fit.md).
  The published block-factor-2 matrix-BM construction needs an extra syndrome
  at degree 35, so it cannot cover the full correction radius with the current
  70-symbol input. A separate valid GF(2^12) two-error sample also disproves
  the simple shift-counter elimination formula; the packed-state width is
  still not within the syndrome bank.

## 2026-11-26 exp-053 four-to-five-pivot handoff

- Private kernel v35 measured the compact 4+1 prefix at `Q=891`, one over
  limit, despite matching labels with clean scratch and phase. Version 36
  replaced the temporary branch ancilla with parity-controlled gates; checks
  still pass but width remains `Q=891` and Toffolis rise from `4,500` to
  `4,576`. Close this continuation before integrating the remaining 65 pivots.
  See the [v35 receipt](2026-11-26-exp053-four-plus-one-handoff-v35.json),
  [v36 receipt](2026-11-26-exp053-parity-handoff-v36.json), and
  [exp-053 notes](../experiments/exp-053/README.md).

## Live leaderboard and latest measured result (`2026-11-26T17:42:19Z`)

- Kaggle CLI top-ten read: `Cat with 2 Qubits` leads at `34.50408`.
- Best eligible source-owned submission is exp-065 at `28.71611`; its gap to
  the current leader is `5.78798`.
- Holding exp-065's other costs and `R` fixed, the eligible-reference DQI tie
  target is `205,608.39` mean T at `Q=890`, versus `356,677.49` now.
- Submission `58958257` completed at `33.08801`, but exp-082's DQI and Invsqrt
  provenance is excluded from our source-owned workflow; do not treat this as
  an eligible source-owned result.
- The `278,784.97` mean-T gate at `Q=900` (`285,084.99` at `Q=890`) is a
  conditional calculation using exp-082's portfolio costs, not a valid gate
  for a source-owned portfolio or the leader's measured DQI cost. See the
  [updated gate receipt](2026-11-26-dqi-score-equivalent-gate.json).

## 2026-11-26 exp-057 root-conditioned phase gate

- Private Kaggle version 23 added `573,144` simulator-counted T for a gate
  covering only 66 denominator-root positions, against a `34,837.57T`
  remaining allowance. It also reached `Q=892` against the 890 screen, left
  scratch dirty, and had one phase error. Close this route; no candidate was
  integrated or submitted. See the
  [evaluation](2026-11-26-exp057-root-conditioned-phase-gate.json),
  [experiment notes](../experiments/exp-057/README.md), and
  [run log](../log/2026-11-26-exp057-root-conditioned-phase-gate.md).

## 2026-11-26 exp-082 V22 chemistry measurement

- All official verifiers pass. The source-built loader uses 3,324 Toffolis per
  pass; local verifier GM is `33.08804494`, up `0.00167755` from exp-074.
  Kaggle submission `58958257` completed at public score `33.08801`, making it
  a measured result. Its DQI and Invsqrt use a dataset rejected by the exp-056
  provenance screen, so this is not an eligible source-owned result. The
  `33.17067` account score used a public circuit archive and is also not an
  eligible source-owned result. See the
  [evaluation](2026-11-26-exp082-source-built-v22-chemistry.json),
  [experiment](../experiments/exp-082/README.md), and
  [run log](../log/2026-11-26-exp082-v22-chemistry.md).

## 2026-11-26 source-built V20 chemistry screen

- exp-074 rebuilt the V20 chemistry loaders from source and passed all task
  verifiers. It measured 3,325 Toffolis/pass, only three below exp-073 and 207
  above the notebook's 3,118 claim. Its local verifier GM is `33.08637` versus
  exp-073's `33.08134`. Submission `58917074` scored `33.08634`, a `0.00465`
  improvement over the previous source-owned best. This remains far below rank
  1. See the
  [evaluation](2026-11-26-exp074-source-built-v20-chemistry.json),
  [experiment](../experiments/exp-074/README.md), and
  [run log](../log/2026-11-26-exp074-v20-chemistry.md).

## 2026-11-26 source-built V19 chemistry screen

- exp-072 rebuilt from source and passed all task verifiers. Chemistry cost
  fell to `249,967,854.72` at 3,328 Toffolis/pass; the V19 notebook claims
  3,310, which this source build did not reproduce. The local verifier GM was
  `32.91482` on a DQI draw with four value errors. A same-DQI-score diagnostic
  gives `33.08134`, still below the account best `33.17067`; no submission was
  made. The full leaderboard snapshot ranks Accelra `692 / 3722`; rank 1 is
  `34.34445`. See the
  [evaluation](2026-11-26-exp072-source-built-v19-chemistry.json) and
  [experiment](../experiments/exp-072/README.md).

## 2026-11-25 chemistry loader check

- exp-070 rebuilt the V18 chemistry loaders from source and passed the
  official verifier, but its chemistry cost (`284.625M`) is 11.52% above
  exp-066 (`255.215M`). Its projected portfolio is `31.84075`, so it was not
  submitted. See [the evaluation](2026-11-25-exp070-source-chemistry.json)
  and [experiment notes](../experiments/exp-070/README.md).

## 2026-11-25 source-built portfolio hybrid

- exp-071 uses source-built KMX loaders 0–1 with the V18 source-plan loaders
  and factorization. Chemistry passed at default and salt 42. With the
  source-built exp-069 DQI and exp-066 Invsqrt, Kaggle submission `58894750`
  completed at `33.05453`, below the team's `33.17067` best. The earlier
  `33.22214` local projection was invalidated; chemistry-only calibration
  predicts `33.05491` (inference). See the
  [the evaluation](2026-11-25-exp071-source-hybrid.json) and
  [experiment notes](../experiments/exp-071/README.md).

## Provenance correction (2026-11-23)

- Submission `58771243` scored `33.17067` using a public circuit archive.
- Submission `58479383` scored `28.14028` and also used public circuits.
- Both are historical account measurements, not source-owned candidates. As
  of 2026-11-24, the source-owned exp-065 archive is complete with public score
  `28.71611`.
  This is the source-owned baseline, but it is not rank 1. See the
  [58771243 receipt](2026-11-23-submission-58771243-provenance.json) and the
  [exp-065 submission receipt](../experiments/exp-065/receipts/submission.json).

## Latest full leaderboard snapshot (`2026-11-26T00:50:28Z`)

- Accelra rank: `746 / 3740`; account best: `33.17067` from public-circuit
  submission `58771243`.
- Rank 1: `Entangled Team`, `34.34445`; gap from account best: `1.17378`.
- Source-owned best at capture: `33.08634` from submission `58917074`; the
  score-equivalent rank is `1176`, and the rank-1 gap is `1.25811`.
- The complete CSV and its digest are in
  [`kaggle/snapshots/2026-11-26/`](../kaggle/snapshots/2026-11-26/); see the
  [exp-074 evaluation](2026-11-26-exp074-source-built-v20-chemistry.json).

## Previous CLI readback (`2026-11-24T15:21:56Z`); retained full snapshot: `13:32:09Z`

- Accelra account score: `33.17067`, submission `58771243`, rank `354 / 3671`.
  This submission used public circuit binaries and is ineligible for the
  source-owned goal.
- Rank 1: `Entangled Team`, `34.25544`; gap from the source-owned score:
  `5.53933`.
- Snapshot metadata and the retained CSV are in
  [the 13:32Z receipt](2026-11-24-live-leaderboard-133209Z.json) and
  [`kaggle/snapshots/`](../kaggle/snapshots/2026-11-24/).
- Source-owned exp-065: ref `58832495`, `COMPLETE`, score `28.71611` (`5.53933` below rank 1); rank 1 remains the target.

## Previous live status (`2026-11-23T04:27:24Z`)

- Accelra account score in this snapshot: `28.14028`, submission `58479383`
  (public-circuit blend; ineligible for the source-owned goal).
- Latest leader: `Entangled Team`, `33.85279`; gap from this account entry:
  `5.71251` (not a source-owned baseline).
- Accelra account rank: `1372 / 3606 ranked teams` in the full snapshot; see
  [metadata](2026-11-23-live-leaderboard-042724Z.json) and the
  [retained CSV](../kaggle/snapshots/2026-11-23/google-verifiable-quantum-circuit-compilation-publicleaderboard-2026-11-23T04-27-24.csv).
- Local zero-error geometric mean: `28.1402768383` (not a leaderboard result).
- DQI-only target with other task costs fixed: `199.830e9`, or mean
  `T <= 211,775.05` at `Q=890` and `R=1.1912605`. This is score-equivalence
  math, not the leader's measured circuit cost.
- The previous source-owned FMA projection of `202,075T` is unsupported after
  the v19 bridge diagnostic. `CONVERT + scan + reverse CONVERT` measured
  `Q=879`, `T=183,837`; the canonical DQI residue-pair control passed phase,
  while the padded FMA low-rank row did not. Adding the v18 repeated pair-update
  subtotal gives `314,247T`, above the `211,775.05T` score-equivalent gate
  before omitted work. See the [v19 receipt](2026-11-23-exp057-fma-convert-scan-v19.json)
  and [reproduction screen](../experiments/exp-057/convert_bridge_screen.py).
- Exp-057's private v15 screen composes compact-prefix decoding, matrix setup,
  and 66 tail actions at `Q=889`, `T=19,004`. It outputs a checksum and does
  not establish full DQI output/phase, cleanup, or verifier pass; this is not a
  candidate. See the [v15 receipt](2026-11-23-exp057-prefix-matrix-stream-v15.json).
- Exp-057 v18 measures one normalized MBU FMA pair update at `Q=50`, `T=54`
  with 13 clean scratch qubits. Repeating it for the 2,415 pair updates gives
  `130,410T`, matching the existing `42T` product plus `12T` controlled-swap
  ledger. This component result does not create new budget; the v19 diagnostic
  shows the measured converter path cannot fit with it. Full integration,
  width, DQI output/phase, cleanup, and verifier remain open. See the
  [v18 receipt](2026-11-23-exp057-fma-pair-update-mbu-v18.json).
- The 2026-11-25 classical derivative screen explains the failed native FMA
  phase: the raw scan sees `error(r) * sigma_prime(r)`. It does not build the
  reversible `omega/sigma_prime` map; the v15 tail solve remains the single
  active path. See the [receipt](2026-11-25-exp057-native-phase-derivative.json)
  and [run log](../log/2026-11-25-exp057-native-phase-derivative.md).
- Full member hashes, verifier evidence, and submission:
  [2026-11-18 hybrid evaluation](2026-11-18-bori-frontier-hybrid.json).

Leaderboard CSVs are retained under `kaggle/snapshots/`; their hashes and the
download archive hash are recorded in metadata. The ZIP remains ignored by the
repository rules. Row count, ordering, leader, and own-team rank were checked.
Refresh the leaderboard before every submission.

## 2026-11-27 exp-089 QV2 source verification

- Kernel version 2 rebuilt the exact pinned output and passed the official DQI
  verifier on 102,400 shots. It measured Q=889, mean T `333238.01297851565`,
  repetition factor `1.2055843238398525`, three value errors, zero phase errors,
  and verifier score `317508715032.3894`.
- Substituting it into S-001 projects to `32.42186`, not a Kaggle score. The
  refreshed rank-1 score is `34.66186`; QV2 is `22.19%` above the derived DQI
  tie-cost gate. Keep it as a reproducible baseline, not a top-1 candidate.
  See the [run receipt](2026-11-27-exp089-qv2-dqi-source.json),
  [leaderboard gate](2026-11-27-live-gate-153613Z.json),
  [experiment](../experiments/exp-089/README.md), and
  [run log](../log/2026-11-27-exp089-qv2-dqi.md).

Exp-069 measured `305041647011.3978` at Q=900 with zero observed value or phase
errors, but exp-056 rejects its dataset because its generators reconstruct
released KMX stages. Keep that result as measurement/provenance context only;
do not use its source or circuits. Its `32.85767` S-001 substitution is not a
Kaggle score. The single allowed next step is a QV2 source-level change with a
credible path to an `18.16%` reduction before another private build.

## 2026-11-28 exp-092 public chemistry lead audit

- The newest public chemistry notebook `goodpjw2008/qcc-shorter-chemistry-loaders-lb-33-29000`
  was downloaded with Kaggle CLI and parsed as JSON only. It declares LB
  `33.29000` and chemistry cost `249,046,453.34`, a `0.323%` reduction from
  the local `249,853,852.96` baseline. The score gate needs about `18.16%`;
  close this lead without launching a private kernel. See the
  [evaluation](2026-11-28-exp092-public-chemistry-lead-audit.json) and
  [experiment](../experiments/exp-092/README.md).

## 2026-11-28 exp-093 public H8 live-search lead audit

- The public `toshiaki517/qcc-prv-h8-live-search-v3` script was parsed as
  source text only. It declares a `2,400` second stochastic search over ten
  loaders, but no chemistry cost, score, leaderboard result, or near-gate
  resource estimate. Close this lead without launching a private kernel. See
  the [evaluation](2026-11-28-exp093-h8-search-audit.json) and
  [experiment](../experiments/exp-093/README.md).

## 2026-11-28 exp-097 joint GF(2^12) tensor lift screen

- The fixed seven-point GF(8) lift expands to 49 joint GF(2^12) terms. The
  projected tensor has 147 to 346 terms by context, with a 931-T best-case
  saving across 31 nonzero contexts. The current QV2 build needs roughly
  57,861 T of reduction to reach the DQI tie gate, so this lead is closed
  without a private kernel or official verifier run. See the
  [evaluation](2026-11-28-exp097-joint-gf12-lift-screen.json) and
  [experiment](../experiments/exp-097/README.md).

## 2026-11-28 exp-098 ACC1 shared-denominator mapping

- The public ACC1 note claims about 31,600 T saved for 24 extra qubits, but
  QV2 already carries a shared scale through its node extractor. An optimistic
  transfer still leaves about 26,262 T above the current DQI gate and reaches
  Q=913 before any integration overhead. No private kernel was launched. See
  the [evaluation](2026-11-28-exp098-acc1-qv2-mapping.json) and
  [experiment](../experiments/exp-098/README.md).

## Active direction

The best measured eligible source-owned submission remains exp-065 at
`28.71611`. Proposal S-001 combines exp-085's rebuilt v155 Invsqrt, exp-063's
source-built DQI, and exp-074's independently verified V20 chemistry. Its
archive passes member-hash and CRC checks and projects to verifier GM
`31.79818`; it has not been submitted or scored by Kaggle. The live leader is
`34.66186`, leaving a projected gap of `2.86368` for S-001. Replacing its DQI
with exp-089's measured component projects to `32.42186`, still `2.24000` below
rank 1.

With v155 Invsqrt and V20 chemistry fixed, the exp-063 DQI at `Q=890` must
fall from `356,677.49` to at most `275,376.53` mean Toffolis to tie the current
leader, a `22.79%` reduction. QV2 rebuilt exactly but its verifier score is
`22.19%` above this derived gate. Recompute the gate before any later
submission. A candidate must pass the official verifier at the required salts;
record all value/phase errors and repetition factors.

The exp-083 source rebuild was cancelled before its integrated verifier and
produced no archive or score. Its local component composition is only a
projection; the V20 chemistry output used in S-001 comes from exp-074's
source-built and verified chemistry component. Exp-074/082 DQI and Invsqrt
members remain excluded under exp-056. Focus follow-up on one source-level
QV2 cost audit and require a credible path to at least an `18.16%` score
reduction before another private build.

See the [S-001 evaluation](2026-11-27-exp085-v20-portfolio.json),
[S-001 proposal](../knowledge/submissions/S-001.md),
[exp-085 source build](../experiments/exp-085/README.md),
[exp-074 evaluation](2026-11-26-exp074-source-built-v20-chemistry.json),
[archive milestone](../milestone/2026-11-23-source-owned-archive.md),
[exp-062 receipt](2026-11-23-exp062-invsqrt.json),
[exp-063 receipt](2026-11-23-exp063-dqi.json),
[exp-064 receipt](2026-11-23-exp064-dfthcsos.json), and
[exp-065 submission](../experiments/exp-065/README.md).
