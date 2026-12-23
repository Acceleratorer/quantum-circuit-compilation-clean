---
id: plan
updated: 2026-12-11
direction: source_owned_dqi_near_rank1_gate
status: no_active_build_waiting_for_new_quantified_source_lead
latest_audit: exp-f165 refuted the chemistry lambda_eff lever; exp-f164 priced and refuted the free width lever
---

## Objective

Continue toward a prize-eligible Top-1 result. A leaderboard score from public compiled circuits is useful as a reference, but does not satisfy the source-owned generator requirement. The 2026-12-11 live leaderboard puts rank 1 at **35.69941**; our retained hybrid (exp-163, 33.63197) is 2.06744 points behind. The best eligible source-owned submission remains exp-065 at 28.71611.

**Tie price (2026-12-11).** With invsqrt/DQI/chemistry components held at the exp-163 values, the cost product must fall **16.39%** (factor 1.19603). No single lever supplies it — see the refutations below. A distributed path needs ~**5.79% on each of the three** tasks simultaneously.

## Current engineering gate

The retained source-owned decoder baseline is approximately Q=890 and 359,300.734 mean Toffolis. Re-scaling the fixed-component gate to the 2026-12-06 leader score 35.36103 gives the current common-R DQI target of about 253.390B, or about 266,620 mean Toffolis at Q=890 and fixed repetition factor. This is a derived tie target, not a measured leader component cost. The best current public DQI is 305.0268B and is not a source generator. Do not launch a large build until a source-owned algorithm has an explicit resource screen close to that gate.

## Lever map (2026-12-11, after exp-f164 and exp-f165)

Priced against the exp-163 portfolio (GM 33.63158) and the live rank 1 at
35.69941. Each row was tested, not assumed.

| lever | unit value | verdict |
|---|---:|---|
| invsqrt Q 36→35 | +0.317/point | **best remaining.** Cost = Q·C, so Q is the only knob; Q=34 gives −5.56%. |
| chemistry lambda_eff | +0.231/unit | **refuted (exp-f165).** V-shaped minimum at the retained point; the submitted refit saturates E_gap, error_1 and error_2 to 1e-9. Zero remaining value. |
| DQI T | +0.036/1000 T | alive, but needs −16.4% alone; no source screen within 18–20%. |
| DQI Q 900→899 | +0.025/qubit | **refuted (exp-f164).** Break-even is ~700 T/qubit; public narrowing paid 1,000–1,600 T/qubit and lost. |
| chemistry T·Q | — | Q=405, T=12,862; a 5.79% cut here is part of the distributed path. |

## Latest evidence

- Exp-f164 priced the DQI Q² lever exactly (702.5 mean T per qubit at Q=900, matching the community's ~700) and refuted the free-width reading: the public 889→900 step already traded width for Toffolis profitably, so further narrowing must beat 780 T per qubit removed.
- Exp-f165 screened the chemistry lambda_eff lever — the largest row in the unit-price table — and refuted it. The official evaluator shows lambda_eff is minimised at the retained point; a 0.5% W perturbation multiplies error_1 by ~20. The submitted refit binds E_gap, error_1 and error_2 to ~1e-9 simultaneously.

- Exp-136 (59271837) completed at 33.62172; exp-137 (59272114) completed at 33.62285. Both are public compiled-circuit archives, not eligible source-owned submissions.
- Exp-148 refreshed the live leaderboard and rechecked the current public-kernel index. The newest archive/refit notebooks reuse known DQI hashes; no public kernel from rank 1's members exposed a new VQCC decoder.
- Exp-154 terminalized the Goodpjw public archive at 33.62344; the chemistry micro-uplift was only +0.00003 over exp-151.
- Exp-155 screened the latest public kernels and staged archives. None provided a complete measured candidate above 33.62344; no submission was made.
- Exp-156 submitted the Arsen DQI `6faebf1c` replacement. It passed the official DQI verifier with zero observed errors but scored 33.62309, so exp-154 remains the baseline.
- Exp-157 screened six late 2026-12-04 public kernels. They were baseline reproductions, historical low-score artifacts, or micro changes with no material portfolio gain; no submission was made.
- Exp-158 screened the December QCC Circuit Atlas. The best 900-qubit static row is `bb9223cf385f`, but its public verifier cost is about 305.033B; no Atlas candidate clears the current baseline or source-owned gate.
- Submissions 59446241 and 59457888 are complete at 33.62516 and 33.62521 respectively; they are public compiled-circuit references, not source-owned eligibility evidence.
- The best public DQI remains about 20.38% above the source-owned common-R gate.
- Exp-145's newest public 33.62335 lead keeps the exact same DQI hash `3fb3bafb` and measured cost `306.423B`; its gain is chemistry weights only. See [exp-145](../experiments/exp-145/README.md).
- Exp-147 screened eight DQI-related notebooks; the only published source-built point was about Q=892 and 0.40M mean Toffolis, above the gate. See [exp-147](../experiments/exp-147/README.md).
- Recent bounded screens (exp-110 through exp-139) closed selector, rank, scan, and public-artifact leads without an admissible near-gate source construction.

## Reopen conditions

1. A source-owned DQI design has a defensible resource estimate near 253.390B, including width, Toffolis, cleanup, and phase correctness; or
2. New primary evidence supplies a materially better source-level construction or a verified Top-1 candidate that can be independently attributed and rebuilt; or
3. A published result shows a chemistry refit (or invsqrt reconstruction) that clears one of the two ~6% distributed-path legs without regressing the other two constraints — exp-f165 establishes that the current point cannot be improved by local perturbation, so only a *different factorization* would reopen it.

Then rebuild from source, run the official verifiers, record exact hashes and salts, compare the complete portfolio score, and only submit a distinct candidate with evidence of improvement.

## 2026-12-22 Kaggle refresh

The live public rank 1 is 36.97325. Exp-f166 audited the latest public 33.68499 lineage. Its inverse member is an Atakan borrowed-qubit, 17-adder construction, while DQI and chemistry remain inherited public members. Source and attribution are available, but the archive output timed out during download and has no local verifier receipt. Extract and rebuild the inverse generator before any submission.
## 2026-12-22 public dataset verification

Exp-f167 downloaded `heliosli/qcc-verified-circuits` and verified its `invsqrt.kmb`. It passes the limited official verifier with Q=63 and score 1723.18, but is explicitly credited as an unchanged public mrmeows structural build. It is inferior to the retained 36-qubit inverse route and is not submitted.

- Exp-f168 attempted to retrieve the public 33.68499 output archive. Kaggle transfer repeatedly timed out at 136 MB, and the partial file was not a valid ZIP. Keep the published results as unverified reference only.

- Exp-f169 independently verified Apache public-picks components. dcbbdc96 invsqrt is 59,864.64 versus retained 60,127.79. Chemistry family 7a7c8759f5ae is 244,109,794.95 versus retained 244,111,283.61. This is a measurable component uplift, but DQI remains the dominant gap and no submission is made without a complete verified portfolio.

- Exp-f171 verified manifest-best public DQI 52c16613d889. It passes 102,400 shots with zero errors at cost 304,972,132,671.94635. With exp-f169 inverse and chemistry, projected GM is 33.68307886. Public micro-uplift confirmed, but DQI remains far from the source-owned Top-1 gate.

- Exp-f172 rebuilt the pinned source-owned 897-qubit decoder and verified it on 102,400 shots. It passed with zero errors, cost 422.346B, Q=897, mean Toffolis 440,633. It is 38.5% more expensive than public DQI 52c16613d889, so reducing Toffoli count is the critical source-owned research problem.

- Exp-f173 adaptive inverse cleanup failed phase verification at x=9 with a 0.5-turn error. The proposed flag reuse cannot be used without a corrected phase derivation. No circuit retained.

- Exp-f174 full-domain verified public V6 inverse 5091a7c4 with all 3,133,452 inputs and batch-size 4. Score 59,855.325315469345. With exp-f171 DQI and exp-f169 chemistry, projected GM is 33.68482614.
