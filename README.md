# Quantum Circuits

Research log and reproducible tooling for the Google Quantum AI Verifiable Quantum Circuit Compilation competition.

Latest confirmed team score: **34.07063**, V40 submissions **60858121** and **60856815** (both COMPLETE). The 2027-01-02 12:52 UTC refresh places AnhBaChaCu **678 / 6,281 ranked teams**; Entangled Team leads at **38.59177**, a **4.52114** gap. See [the V40 status receipt](evals/2027-01-02-exp448-v40-reconciliation.json), [the latest leaderboard snapshot](evals/2027-01-02-live-leaderboard-1254Z.json), and [the active research plan](knowledge/plan.md). Exp-450's public phase selector was rejected after one value error across two local salts and higher mean cost than V40. Top 1 remains unachieved.

The latest Q78 DQI work includes p=0/p=3/p=4 branch stages ([Exp-410](experiments/exp-410-p0-bm-state-to-pivot-stage/README.md), [Exp-407](experiments/exp-407-bm-state-to-pivot-stage/README.md), [Exp-408](experiments/exp-408-p4-bm-state-to-pivot-stage/README.md)), p3/p4 flag relocation ([Exp-412](experiments/exp-412-p3-p4-flag-relocation/README.md)), a controlled 12-bit inverse-stream round trip ([Exp-411](experiments/exp-411-controlled-hmr-feasibility/README.md)), and a blocked S2 composition audit ([Exp-409](experiments/exp-409-bm-s2-composition-audit/README.md)). Exp-410 has a target-only p=0 round trip through Exp-406 with no off-branch claim; Exp-415 adds p3/p4 selective tails at Q78/110T and Q78/155T with exact off-branch identity across the 768-state corpus. The older unconditional global decoder still fails off-branch identity and phase. Exp-414/417 measure 17-wire clean-workspace shortfalls for p1/p2 under Exp-411 HMR. Exp-416 completes the L1 S2 update on the shared base at Q78/13,375T across all 768 states with zero mismatches and zero phase flips. Exp-420 confirms p0 target decoding but finds a 17-wire clean-workspace shortfall for the current HMR wrapper; a specialized p0 tail remains under study. The L2 suffix and full branch composition remain open.

Exp-413 verifies the L1 cleanup round trip only; it does not include L1 arithmetic or the L2 suffix. Exp-418 composes the p3/p4 selective tails at Q78/12,552T, decoding all 6 targets while preserving the other 762 checked states with zero phase flips. Exp-420 measures the p0 wrapper shortfall; p0/p1/p2, L2, S3, and the complete BM decoder remain open.

Independent verification: V11 now passes **two own full 200,540,928-shot checks**, each with all 12,241 tasks and exact official raw-result reaggregation, plus native scheduler and checkpoint-reuse comparisons. [Exp-307](experiments/exp-307/README.md) records the full runs; [exp-308](experiments/exp-308/README.md) binds them to the exact submitted ZIP and the separate COMPLETE Kaggle result. [Exp-302](experiments/exp-302/README.md) also has two full local PASS receipts as a fallback. [Exp-309](experiments/exp-309/README.md) finds only sub-display-unit Chemistry coefficient gains; [exp-310](experiments/exp-310/README.md) finds no scoring-resource gain from the existing V11 rewrite templates, and [exp-311](experiments/exp-311/README.md) finds no better InvSqrt among its screened outputs.

The latest DQI screen, [exp-361](experiments/exp-361-schur-map-feasibility/README.md), maps the active Bézout solve to order 17 with two payloads. The Schur identity still has no reversible W/H_Q construction or measured cost reduction, so no candidate was built or submitted.

The follow-up [exp-365](experiments/exp-365-dqi-halfbezout-bridge/README.md) now has a sampled classical `(D,N)↔(D,H)` semantic prototype, but no full native prefix or gate-cost result. Directly materializing the polynomial inverse uses 204 qubits, beyond the 60-qubit workspace cap. [Exp-366](experiments/exp-366-dqi-dialog-two-payloads/README.md) checked the optimized v2 Dialog EEA: its literal single-payload division does not fit two live numerators under 900 qubits. A shifted-variable identity repairs the legal `X | B` algebraic edge case and matches direct modular division on 129/129 classical checks, but its reversible selector and a fused two-payload in-place map remain uncompiled. [Exp-367](experiments/exp-367-dqi-prefix-prototype/README.md) builds the native two-symbol BM prefix at 911 qubits. [Exp-370](experiments/exp-370-dqi-prefix-no-lastdisc/README.md) fits a partial two-symbol interface at 899 qubits and 251 paid Toffolis. [Exp-373](experiments/exp-373-dqi-prefix-three-no-disc/README.md) extends that partial interface to three symbols at exactly 900 qubits and 695 paid Toffolis. [Exp-375](experiments/exp-375-dqi-prefix-four-complete-state/README.md) shows the complete four-symbol continuation state already has a 918-qubit floor with the syndrome bank live, before scratch. [Exp-379](experiments/exp-379-dqi-inplace-prefix-code/README.md) proves a two-symbol BM state can be encoded in-place as `(S0,S1/S0)` (with the zero case handled separately), at Q=86 and 237 paid Toffolis. [Exp-381](experiments/exp-381-dqi-inplace-prefix3-code/README.md) extends the reversible code to three symbols at Q=74 and the same 237 paid Toffolis; future-state sufficiency beyond three symbols remains open. No full recurrence or decoder has been built. [Exp-369](experiments/exp-369-dqi-controlled-product-audit/audit.md) audits a public 75→63 CCX DQI scenario: the notebook gives no rewrite, and the local decoder already has a 42-CCX field multiplier. [Exp-371](experiments/exp-371-current-top-team-public-artifact-search/audit.md) finds no relevant public circuit from the top team; its only relevant public bundle is labeled 32.85306, below the current best. [Exp-376](experiments/exp-376-cong-lu-public-artifact-search/audit.md) finds no public kernels, datasets, or models for the rank-2 team. [Exp-377](experiments/exp-377-ranks3-10-public-artifact-search/audit.md) finds only older rank-6/rank-9 milestone artifacts, below the current best or without a score receipt. [Exp-378](experiments/exp-378-kaggle-public-code-sweep/audit.md) checks recent and score-sorted public code; its closest logged result is 34.03356888, a local default-sample score below the 34.03365 team best, with no candidate leaderboard result above it. Other controlled-product identities remain open. The remaining budget is at most about 70,655 mean gates per prefix direction at the fixed-component Top-1 gate; this is still a planning ceiling.

Exp-387 rejects free CNOT-only release of the two InvSqrt Step-A guard bits after an exact 3,133,452-input check. Exp-388 refreshed the leader's public artifacts and Exp-389 refreshed ranks 2–10; neither found a new score source. Exp-390 proves the B-free DQI prefix projection is not continuation-sufficient; its 48-bit history code fits at Q=878 but does not show a cheaper BM transition. Exp-391 gives an explicit inverse for the complete four-symbol BM state, proving injectivity and an in-place information floor of Q=870 (30 workspace qubits under the 900 cap). Exp-392 measured the existing arithmetic helpers but did not find a verified encoder schedule within that 30-qubit budget. Reversible circuit synthesis and any score improvement remain open. See the [Exp-387](experiments/exp-387-invsqrt-gA2-width-coSchedule/README.md), [Exp-388](experiments/exp-388-top-team-public-refresh/audit.md), [Exp-389](experiments/exp-389-rank2-10-public-refresh/README.md), [Exp-390](experiments/exp-390-bm-prefix-extension/README.md), [Exp-391](experiments/exp-391-bm-state-injectivity/README.md), and [Exp-392](experiments/exp-392-dqi-state-encoder-resource-screen/README.md) reports.

The [15:44 UTC completed-kernel audit](literature/2026-12-31-completed-kernel-output-audit-154446Z.md) checked four new public outputs. Two were exact repeats of already-scored archives, one had a local estimate below the incumbent public score, and one produced no new archive. No new submission was made.

The [12:58 UTC public frontier screen](experiments/exp-362-public-frontier-screen/README.md) checked the leaderboard and new public portfolio outputs. The initial assembly predicted 34.02427 and was not submit-worthy; a later byte-pinned public archive scored 34.03347 as exp-363. Exp-364's separate CX-clean V4 archive completed at **34.03365**, the current team best; both results and their source provenance are recorded separately.

The follow-up [exp-363](experiments/exp-363-public-portfolio-reproduction/README.md) submitted an exact public 18-member archive with an upstream 34.03347 score as Kaggle ref `60772056`; its final result is recorded in that experiment. [Exp-364](experiments/exp-364-avazaku-v4-cx-clean/README.md) scored 34.03365 on Kaggle. These are public compiled-circuit reproductions, not source-owned circuit improvements; the DQI evidence does not establish private-salt robustness.

The exact roster scan of ranks 2–10 in the 14:59:49 UTC snapshot found only two old VQCC notebooks among 29 current team-member handles; neither reaches the public frontier. See the [source scan](literature/2026-12-31-top-2-to-10-kernel-audit-145949Z.md).

Previous confirmed result: **33.68499**, submission **60252445** ([exp-287](experiments/exp-287/README.md)), up 0.00380 from 33.68119. The historical [2026-12-22 post-completion leaderboard snapshot](evals/2026-12-22-exp287/leaderboard-after-completion.json) placed Accelra **378 of 5,384** competing teams; leader **36.97325**. The rank-zero sample row is excluded. Both independent local standard full exp-287 InvSqrt runs pass 200,540,928 shots each; retained Chemistry passes its full 78,016-shot check.

The 03:52:49 UTC API observation confirms exp-287 COMPLETE at **33.68499**; the earlier projection is retained only as historical evidence. Chemistry research reaches 159.09 mHa in [exp-289](experiments/exp-289/README.md), above the 20 mHa gate. [Exp-290](experiments/exp-290/README.md) finds an 80.67 mHa relaxed numerical floor for that fixed dictionary. [Exp-291/292](experiments/exp-292/README.md) accept no eligible fixed-loader group rescaling. [Exp-293](experiments/exp-293/README.md) bounds that positive group-scaling class at aggregate **33.68776** with other components fixed, numerically far below the recorded leader. Larger gains require a different coefficient/vector structure, loader or InvSqrt implementation.

[Exp-294](experiments/exp-294/README.md) and [exp-295](experiments/exp-295/README.md) test exact-rank block planning and a canonical output basis; neither improves the retained loader proxies. [Exp-296](experiments/exp-296/README.md) identified staged high-function allocation/erasure in the retained parent. [Exp-368](experiments/exp-368-chem-slot7-staged-cache/README.md) closes the exact-product-reuse case on slot 7: all 143 functions are distinct, so reusing an identical live product saves zero gates. [Exp-372](experiments/exp-372-chem-common-factor-slot7/README.md) finds no eligible same-control product pair for the tested common-factor identity. [Exp-374](experiments/exp-374-chem-all-slot-high-cache/README.md) extends exact high-only reuse checks across all 15 W82 slots and still finds zero savings. [Exp-380](experiments/exp-380-chem-cross-slot-cache/README.md) finds 13 theoretical cross-slot overlaps, but the verifier resets state between the 15 separate members, leaving 0 safe savings. Broader product bases and factorizations remain open. [Exp-297](experiments/exp-297/README.md) screens three new public Chemistry receipts; their claimed conditional gains are below a displayed-score unit and are not submitted.

[Exp-298/299](experiments/exp-298/README.md) implement source-cache-aware phase-free window synthesis, with exact end-state and full phase/scratch checks. Neither the baseline nor expanded dictionary reduces the retained counts. [Exp-300](experiments/exp-300/README.md) gates newly located Chemistry generator sources before execution. [Exp-301](experiments/exp-301/README.md) records a public notebook initially observed running without output. Its completed output is now screened in [exp-302](experiments/exp-302/README.md): the new InvSqrt passes all-x one-shot and two limited checks, with both full checks still running. [Exp-303](experiments/exp-303/README.md) finds no Toffoli/qubit improvement from the existing algebraic templates. No new score is claimed.

## Public results on 2026-12-20

Accelra ranked **377 of 5,296** at **33.64876** in the [Kaggle leaderboard](https://www.kaggle.com/competitions/google-verifiable-quantum-circuit-compilation/leaderboard) download at 13:55 UTC. Entangled Team led at **36.97325**, a gap of **3.32449**.

| Experiment | Submission | Kaggle score | Change from exp-201 |
|---|---:|---:|---:|
| [203](experiments/exp-203/README.md) | 60159784 | 33.64340 | −0.00032 |
| [204](experiments/exp-204/README.md) | 60160007 | 33.64676 | +0.00304 |
| [205](experiments/exp-205/README.md) | 60160102 | 33.64708 | +0.00336 |
| [208](experiments/exp-208/README.md) | 60166101 | 33.64876 | +0.00504 |

Exp-205 reproduces [KozyKappa's public archive](https://www.kaggle.com/code/kozykappa/vqcc-33-6470800742-lb-chemistry-refinement) unchanged. Exp-208 swaps in Areeb Ali’s InvSqrt and gains 0.00168. See the [score receipts](log/2026-12-20-terminal.md).

## Historical results (2026-12-17)

Exp-188 completed Kaggle scoring at **33.63900** (ref `59977771`), the best
displayed public score at that time. The 2026-12-17 06:16 UTC leaderboard snapshot puts
Accelra at **504 / 5,038** in the archived 06:16 UTC snapshot; the latest
terminal leaderboard poll shows rank 1 at **36.41418**. Its exact 18-member archive
passed ZIP CRC and the official source verifier receipts. See [exp-188](experiments/exp-188/README.md)
and [the terminal receipt](evals/2026-12-17-exp188-v25-public-redraw.json).

Exp-190 is the strict local-cost champion at predicted GM **33.6390527749**.
Its Avazaku chemistry replacement passed the official verifier, but the
projected gain over exp-186 is only `0.0000000186`, below displayed-score
resolution, so it was not submitted. See [exp-190](experiments/exp-190/README.md).

Exp-186 (59958690) completed Kaggle scoring at **33.63898**, tying exp-185 while lowering the verified chemistry cost by about `0.8274`. Its 18-member archive passed zip.testzip() and all component checks. See [the exp-186 receipt](evals/2026-12-16-exp186-positive-spectrum.json), [experiment notes](experiments/exp-186/README.md), and the [exp-185 baseline](experiments/exp-185/README.md).

## Historical status (2026-12-10)

| Item | Value |
|---|---:|
| Live rank 1 (2026-12-10 snapshot) | **35.66331**, submission 59624360 |
| Latest completed public archive | exp-163 59650937: **33.63197** |
| Previous completed submission | exp-159 59446241: **33.62516** |
| Earlier attempted submission | exp-156 59364524: **33.62309** (worse; rejected) |
| 33.63197 frontier in downloaded snapshot | **around rank 190 / 4,500** |
| Gap to public rank 1 | **2.03134** score points |
| Best measured public DQI in current Atlas | **305.0268B**, artifact **0af13d330e75**, Q=900 |
| Source-owned DQI score-equivalent gate | **253.390B** |
| Best public DQI gap to gate | **20.3785%** |
| Best eligible source-owned submission | **28.71611**, exp-065 (58832495) |

The 33.63197 result is a Kaggle measurement from public compiled circuits and does not establish a prize-eligible source-owned result. Exp-163 records the exact archive and receipt. The latest DQI screens still have no candidate near the source-owned gate. See [exp-163](experiments/exp-163/README.md), [the exp-163 evaluation](evals/2026-12-10-exp163-hybrid-chemistry.json), and [exp-158](experiments/exp-158/README.md).

Exp-155 screened the latest public kernels and staged archives after exp-154. Mzishran explicitly selected the scored baseline, Mizerolucky and Thomas provided no measured improvement, Daniel's notebook was a static loader audit, and a Dennis amplitude-refit archive was worse on the official chemistry verifier. See [exp-155](experiments/exp-155/README.md) and the [latest lead evaluation](evals/2026-12-05-exp155-latest-public-screen.json).

Exp-156 tested the Arsen DQI `6faebf1c` replacement. It passed the official DQI verifier with zero observed errors, but Kaggle scored the complete archive at **33.62309**. Exp-157 screened six later public kernels. Exp-158 screened the December Circuit Atlas and rejected its lower-static-count DQI rows after verifier-cost comparison. See [exp-156](experiments/exp-156/README.md), [exp-157](experiments/exp-157/README.md), and [exp-158](experiments/exp-158/README.md).

Exp-151 submitted the public 33.62341 archive once as a baseline uplift. Its 18-member zip and verifier receipt are recorded in [the exp-151 receipt](evals/2026-12-03-exp151-public-62341.json); it remains public compiled-circuit evidence, not a source-owned Top-1 result.

The latest terminal screens are also closed: [exp-144](experiments/exp-144/README.md) verified a chemistry refit but left DQI at 306.423B; [exp-145](experiments/exp-145/README.md) reproduced the public 33.62335 chemistry-only frontier with the same DQI hash; [exp-146](experiments/exp-146/README.md) found 48 never-run invsqrt Toffolis but zero safe deletions and negligible measured saving; and [exp-147](experiments/exp-147/README.md) screened eight DQI-related notebooks without finding a source-owned candidate near the gate. None was submitted.

Exp-149 refreshed the JackVD derivative-quotient/public-waves measurement against the live gate. Its Q899 candidate is 301.529B with zero observed errors, still 18.0037% above the 253.390B source-owned gate; no source-owned rewrite or build was justified. See [the exp-149 receipt](evals/2026-12-03-exp149-jackvd-refresh.json).

Exp-140 screened the JackVD `dqi-dual-moment-decoder` lead. Its public Q899 derivative-quotient/two-wave artifact reports **301.529B** with zero observed verifier errors, about **1.1469%** below the prior public-manifest best, but still **18.0037%** above the derived source-owned gate. The archive and generator URL did not provide a source-owned path for this repository, so no submission was made; see [the exp-140 evaluation](evals/2026-12-03-exp140-jackvd-dqi-lead.json).

Exp-141 screened the updated `manwithacat/vqcc-hedge-wizardry` catalog. Its latest DQI micro-tweak saves 99.9 mean Toffolis, which is far below the roughly 47k mean-Toffoli reduction still required; no circuit was downloaded or submitted. See [the exp-141 evaluation](evals/2026-12-03-exp141-hedge-wizardry.json).

Exp-112 completed the remaining paired C/F selector law in a 16-state,
forward/reverse algebraic probe with phase and scratch repayment, but its
conservative 1,104-T charge is only 1.91% of the prior 57,861-T DQI reduction screen. It is
closed as a no-go for a D80 build or submission; see [`exp-112`](experiments/exp-112/README.md).

Exp-113 audited the retained integration_v6/v7 source packets. Their own
models are about 23.9k T worse than the D80 baseline and their native release
chain is unexecuted, so neither is admitted to a full build or submission.

Exp-114 refreshed Kaggle's newest public leads. They either harvest the known
33.40294 archive, reproduce a 306.423B/Q900 DQI with one error, or change only
chemistry. No new eligible source-owned DQI path was found.

Exp-115 quantified the remaining H065, H139/H158, and H195 ideas before any
large build. A deliberately wild inverse credit reaches only 3,212T, deleting
the entire current scan still leaves a 13,586T deficit, and H195 has no value or
cleanup contract. The screen is closed as a no-go; see
[`exp-115`](experiments/exp-115/README.md) and its [receipt](experiments/exp-115/receipt.json).

Submissions `58771243` and `58479383` used public circuit archives, so their
scores are historical Kaggle measurements only. Neither demonstrates our own
generator or counts as eligible evidence for the source-owned goal; see the
[provenance receipt](evals/2026-11-23-submission-58771243-provenance.json).

The 2026-12-03 live snapshot has 4,124 ranked teams in the downloaded public table. Accelra's terminal best is 33.62285 at rank 375, while rank 1 is 35.26648. Exp-065 remains the best eligible source-owned submission at 28.71611 (ref 58832495); S-001 is a historical verifier projection, not a Kaggle score. The current derived DQI tie target is 253,390,350,619.138 under fixed other components, Q, and repetition factor. This is a score-equivalence target, not the leader's measured DQI cost. See the [live snapshot](evals/leaderboard-2026-12-03-live.csv) and [exp-148 audit](experiments/exp-148/README.md).
Exp-072's
ten DQI rewrites changed the final circuit hash from exp-071's `4b572141…` to
`6f78ecdd…`; exp-066 and exp-072 both observed four value errors on that
rewritten circuit locally, so it is not the current base.
See the [exp-082 evaluation](evals/2026-11-26-exp082-source-built-v22-chemistry.json)
and [updated DQI gate](evals/2026-11-26-dqi-score-equivalent-gate.json).

Exp-102 rebuilt Rithvik's Apache-2.0 DQI generator from source and reproduced
both published output hashes. The zero-error output measured `327,945.969`
mean T and `309.449B` verifier cost, which is `20.92%` above the current
rank-1 gate. It is retained as a reproducible screen and was not submitted;
see the [exp-102 receipt](evals/2026-11-30-exp102-rithvik-dqi-source.json).

Proposal S-001 combines exp-085's source-built v155 Invsqrt, exp-063's
source-built DQI, and exp-074's source-built V20 chemistry. Its exact archive
passed the member-hash and CRC checks, but its `31.79818` verifier GM remains
a projection until Kaggle scores it. It is `2.86368` below the live leader.
The archive is staged locally and awaits the exact-hash approval file required
by `approvals/README.md`; see the [proposal](knowledge/submissions/S-001.md)
and [evaluation](evals/2026-11-27-exp085-v20-portfolio.json).
Exp-087's independently rebuilt pro-q2-897 decoder passed the official
verifier, but its measured cost projects to `29.48041` if substituted into
S-001; it is a baseline measurement, not a replacement proposal. Exp-089
rebuilds QV2's DQI source byte-for-byte and passes the official verifier with
Q=889, mean T `333,238.013`, and three value errors. Its S-001 projection is
`32.42186`. Exp-069 measured a lower `305.042B` with zero observed errors, but
exp-056 rejects its dataset because its generators reconstruct released KMX
stages ([provenance screen](experiments/exp-056/README.md)); retain it as
measurement context only and do not reuse its code or circuits. Neither
projection is a Kaggle score. The next single step is a QV2
source-level change that can credibly cut its measured score by at least
`18.16%`. See the [exp-089 evaluation](evals/2026-11-27-exp089-qv2-dqi-source.json),
[live gate](evals/2026-11-27-live-gate-153613Z.json), and
[run log](log/2026-11-27-exp089-qv2-dqi.md).

The repository keeps generators, verifier evidence, provenance, and experiment
notes. Large circuit binaries and Kaggle submission ZIPs stay outside Git and
are addressed by SHA-256 receipts.

## Layout

- `experiments/` — numbered experiments, resource screens, and verifier receipts.
- `src/` and `module/` — source-owned generators and module-level references.
- `evals/` — leaderboard snapshots and score-equivalence calculations.
- `tests/` — receipt and source-screen checks.
- `log/` and `milestone/` — dated progress records and resource gates.
- `knowledge/` — active directions, decisions, and claims.
- `kaggle/` and `literature/` — competition source notes and research papers.

## Latest public reference portfolio (not source-owned)

This reference portfolio combined the 44-qubit inverse and chemistry files from
[`Bori's Gap-3 / C43 kernel`](https://www.kaggle.com/code/boristown/qcc-gap-3-residue-repair-and-c43-native-compiler)
with the previously scored DQI from
[`Asterios's kernel`](https://www.kaggle.com/code/asteriospanoras/qcc-atlas-toolkit-in-notebook-chemistry-refit).
Its local zero-error geometric mean is `28.1402768383`; Kaggle submission
`58479383` scored `28.14028`. The `2026-11-20T17:14:49Z` snapshot ranked the
team **1079**; the `2026-11-21T12:55:34Z` snapshot ranked it **1202**; the
`2026-11-22T23:05:56Z` snapshot ranked it **1353**; the
`2026-11-23T00:16:46Z` snapshot ranked it **1356**; the
`2026-11-23T02:43:43Z` snapshot ranked it **1368**; and the latest
`2026-11-23T04:27:24Z` snapshot ranks it **1372**, with a `5.71251`-point gap
to rank 1.
The earlier `2026-11-20T01:43:00Z` snapshot ranked it 981.
The hash-verified 18-member archive has SHA-256
`4ccce01059e6d5c769e80a8091cc08a8c05a38588fc10a3877524412dd9e95cf`.
The downloaded archive was removed from local staging; its hash, member hashes,
and verifier evidence remain in [the evaluation record](evals/2026-11-18-bori-frontier-hybrid.json)
and [the cleanup manifest](cleanup/2026-11-19-staging-artifact-prune-manifest.json).
This public portfolio is a measurement reference, not a source-owned candidate.

This improves the previous public score `28.05962` by `0.08066`.

A later public portfolio's published verifier receipt reports three PASS
results and a local geometric mean of `28.23163`; it would fall near rank 72
in that leaderboard snapshot. It was not submitted: the standing user decision
requires our own generator for every submitted circuit.
Its receipts and source hashes are recorded in
[`evals/2026-11-18-ozertuu-282316.json`](evals/2026-11-18-ozertuu-282316.json).

This archive is a leaderboard probe assembled from public compiled circuit
files. The tracked source has not yet been shown to regenerate every exact
member, so this result is not treated as prize-ready. Future submissions must
be built by our own attributed generators and accompanied by exact-output
hashes.

## Source-owned member progress

The exp-062/063/064 members are source-built and verifier-checked. The best
eligible source-owned result is exp-065 at `28.71611`. Its DQI from exp-063 is
`356,677.49` mean T at `Q=890`; the historical `205,608.39T` gate used the
older exp-065 component costs. With exp-085 Invsqrt and exp-074 V20 chemistry,
the current score-equivalent tie gate is `275,376.53T` at Q=890 under the fixed
repetition factor. Exp-089's QV2 source rebuild passed the verifier but remains
22.19% above this gate. Exp-082 and exp-074 used DQI/Invsqrt inputs excluded by
exp-056 and are historical measurements only. See the
[source-owned archive milestone](milestone/2026-11-23-source-owned-archive.md),
[exp-082 evaluation](evals/2026-11-26-exp082-source-built-v22-chemistry.json),
the [exp-089 evaluation](evals/2026-11-27-exp089-qv2-dqi-source.json), and
[current leaderboard gate](evals/2026-11-27-live-gate-153613Z.json).

Rebuild the local archive with:

```powershell
python experiments/exp-014/package_candidate.py `
  --invsqrt <path-to-invsqrt.kmb> `
  --dqi <path-to-tagged-dqi.kmb> `
  --chem-dir <path-to-dfthcsos> `
  --out <path-to-submission.zip>
```

## Reproducibility rule

Every candidate that is submitted must have a receipt containing member hashes, the archive SHA-256, verifier status, and the exact salt/shot settings. Do not commit credentials or generated circuit binaries.
