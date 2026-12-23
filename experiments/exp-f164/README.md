---
id: exp-f164
title: DQI width (Q²) headroom screen — is narrowing the missing lever?
task: dqi
tests: []
direction: none
status: done
date: 2026-12-11
commit: <filled at commit>
result: Arithmetic held; strategic reading withdrawn after checking sources. Exchange rate is exact (702.5 T/qubit at Q=900, matching the community's ~700). But the Q^2 lever is already spent: public 889->900 gained 3.93% via 17,120 fewer Toffolis (1,557 T/qubit), so any further narrowing must beat 780 T/qubit removed. No free gain; no build.
---

# exp-f164 — DQI width headroom screen

## Hypothesis

The portfolio's DQI member enters the score as `R(ε+) × Q² × T`, so a 1%
reduction in Q is worth about 2% in cost — the same as a 2% reduction in T.
The retained best submission (`0af13d33`, Q=900, mean T≈316,116, cost
`305.0268B`) and every source-owned screen in this logbook have been optimised
almost exclusively for T; the DQI width has stayed in the 883–900 range since
exp-005 (889Q) while the T target has been chased from ~440k down to ~266k,
with the standing conclusion that ~15–20% more T reduction is needed. This
experiment asks whether the missing ~16% is better attacked on the Q lever.

## Prediction

Made 2026-12-11 before any build, from the recorded component costs only
(`experiments/exp-f164/width_gate.json`, run through `width_gate.py`). The
arithmetic is score-equivalence, not a measurement of any leader's circuit.

- Local portfolio GM of the retained components: **33.6316** (matches the
  Kaggle public draw 33.63197 within the usual seed noise).
- To tie the live rank 1 at **35.66331** with invsqrt and chemistry held fixed,
  the **DQI cost product must fall by 16.14%** (factor 1.1924), i.e. the DQI
  member must go from `305.03B` to at most **255.81B**.
- Expressed on **T alone at Q=900**: mean T must fall to **≤265,108** (−16.1%).
  This is the lever the logbook has been chasing, and no source-owned screen has
  come within ~18–20% of it.
- Expressed on **Q alone at the current T**: **Q ≤ 824.2**, i.e. **−75.8
  qubits** from 900. The syndrome bank alone is **840 bits** (E0..E4094 record
  and S0..S69 syndromes), so a 824-qubit DQI is *below the payload floor*; pure
  narrowing cannot reach the tie on its own.
- Expressed with **both levers, at the 840-qubit floor**: mean T must fall to
  **≤304,333**, which is only **−3.73%** versus today. The floor at today's T
  gives portfolio **35.215** — 1.12 points short of the leader but **1.58
  points above our current entry**.

**Falsification.** The screen is arithmetic and will not "fail"; what can be
refuted is the strategic reading. Refuted if a re-run of `width_gate.py`
against fresh verifier receipts does not show (a) ≥1.5 portfolio points
available from the width lever alone down to the 840 floor, and (b) a
residual T requirement at the floor of ≤5%.

**What this does *not* claim.** It does not show that reaching 840 qubits is
engineering-feasible, nor that a 900→840 narrowing exists in the KickMix source
tree; both need their own source screen (see "Next step"). It does not change
the submission — the retained archive stands.

## Method

- Inputs: the reference (sample) and retained component costs as recorded in
  `evals/2026-12-10-exp163-hybrid-chemistry.json` and `evals/README.md`.
  `dqi.R` is the pinned `R(0)` floor `1.1912604648`; the retained DQI's mean T
  is reconstructed from `cost / (R·Q²)` and printed for audit (should read
  ≈316,116, matching the exp-155/157 DQI receipts).
- Tool: `experiments/exp-f164/width_gate.py <cfg.json>` prints the full report
  as JSON (score, required factor, T bound at fixed Q, Q bound at fixed T,
  the width sweep from 900 to the 840 floor, and each task's single-lever
  requirement).
- No circuit is built, no kernel is run, no submission is made.

## Results

Run 2026-12-11: `.venv/Scripts/python.exe -I -B experiments/exp-f164/width_gate.py
experiments/exp-f164/width_gate.json`. Full output in `report.json`; arithmetic
checks in `tests/test_exp164_width_gate.py` (7 tests, all pass).

| quantity | value |
|---|---:|
| local portfolio GM (retained components) | 33.6316 |
| rank-1 score to tie | 35.66331 |
| DQI cost product reduction needed | 16.14% (factor 1.1924) |
| DQI cost needed (others fixed) | 255.81B (now 305.03B) |
| mean T bound at Q=900 | 265,108 (−16.14%) |
| Q bound at current T | 824.2 (−75.8 qubits) |
| syndrome payload floor | 840 qubits |
| mean T bound at Q=840 | 304,333 (−3.73%) |

Width sweep at the current mean T (316,116):

| Q | DQI cost | portfolio |
|---:|---:|---:|
| 900 | 305.03B | 33.632 |
| 875 | 288.32B | 34.269 |
| 850 | 272.08B | 34.938 |
| 840 | 265.71B | 35.215 |

## Correction (2026-12-11, after checking the verifier source and public record)

Three claims in the Prediction section were wrong or overstated, found after
this README was committed. They are recorded here rather than edited away.

1. **The novelty claim is false.** Kaggle discussion
   [766353](https://www.kaggle.com/competitions/google-verifiable-quantum-circuit-compilation/discussion/766353)
   ("Has anyone moved the DQI below 900 qubits without losing Toffolis?",
   2026-12-09) states the exchange rate outright: "Q² means one qubit is worth
   about 700 Toffolis per shot". My `width_gate.py` independently reproduces
   that number exactly (702.5 T per qubit at Q=900), which corroborates the
   model but not the novelty. The community has done this arithmetic.
2. **"840 qubits" is the syndrome floor, not a reachable width.** Confirmed
   from `verifiers/dqi/verify_submission_dqi.py`: `S0..S{n-1}` are 70 × 12 =
   840 *quantum* qubits and `E0..E{m-1}` are classical bits that do not count
   in `num_qubits` (the sample circuit is Q=1893, bits=49154). So 840 is a hard
   floor, but the current 900 is 840 + 60 workspace, and a decoder cannot run
   with zero workspace. `Q=840` was used as a sweep endpoint, not a target.
3. **The trade rate refutes the "free +1.58 points" reading.** Measured on the
   two public decoders:

   | decoder | Q | mean T | R | cost |
   |---|---:|---:|---:|---:|
   | QV2 `3c03fa53` | 889 | 333,238 | 1.205584 | 317.51B |
   | frontier `0af13d33` | 900 | 316,116 | 1.191260 | 305.03B |

   Going **up** 889→900 was worth −3.93%: the 11 extra qubits bought 1,557 T
   per qubit. Break-even at Q=900 is **700 T per qubit removed**; the measured
   historical rate is **2.2× worse than break-even**. Reaching Q=840 is only a
   win if the narrowing costs **≤ 780 T per qubit removed** (≤ 46,785 T total,
   +14.8%). Every sub-900 public decoder on record instead paid 1,000–1,600 T
   per qubit and lost.

So the honest result is narrower than the header claims: the Q² lever is real
and the exchange rate is exactly quantified, but the width lever has been a
*losing* trade at every rate actually achieved in public. It is a constrained
target ("narrow, but add ≤780 T per qubit"), not a free gain.

## Conclusion

Prediction held on the arithmetic, but the strategic reading above was
overstated and is corrected above. What survives:

1. **The exchange rate is now exact.** At Q=900, one qubit is worth 702.5 mean
   Toffolis per shot; two qubits ≈ 1,405 T. This is the correct way to price any
   future width change, and it matches the community's independent figure.
2. **The Q² lever is real but already spent.** The public record shows 889→900
   *gained* 3.93% because the 11 qubits came with 17,120 fewer Toffolis. Width
   was already traded for T, profitably, by whoever built the current frontier.
   Any further narrowing now has to beat 780 T per qubit removed.
3. **The tie is still a 19.6% cost cut, and no lever reaches it alone.** At the
   Q=840 extreme with zero workspace (unreachable), T would still have to fall
   −3.73%. Realistically the workspace cannot go to zero, so the honest target is
   "narrow the 60-qubit workspace *and* cut T", with the 780 T/qubit budget as
   the constraint that makes a narrowing worth doing.

This is score-equivalence arithmetic, not a measured leader component. It
corrects the framing in `knowledge/plan.md` — the objective was stated as a
T-only gate (~266,620 mean T at Q=890), which ignores that Q is a priced lever
— and it also corrects this experiment's own original headline: the width lever
is not free, and every public attempt at it has lost. Next step: a width ledger
of the retained DQI builder (see below) to find *where* the 60 workspace qubits
are, which this experiment does not attempt.

## Next step (separate experiment)

The concrete engineering question is whether the
retained DQI generator can be re-synthesised at a smaller peak width. That
needs its own source screen: a width ledger of the current builder (peak-live
per stage, as in exp-010 for invsqrt) and a specific compaction plan (register
re-use / reordering / narrower intermediates), with an explicit T-regression
budget of **≤780 T per qubit removed** (≤46,785 T total for a 60-qubit cut). This experiment does not attempt it.

## Status

- 2026-12-11: README + `width_gate.py` + `width_gate.json` + `report.json` +
  test written; arithmetic run locally (7/7 tests pass). Kaggle auth now works
  (`KGAT` token, rank 525/4596, 4 submissions left today).
- 2026-12-11: **correction added after checking the verifier source and the
  public record.** Novelty claim withdrawn; Q=840 confirmed as the syndrome
  floor only; the free-gain reading withdrawn (889→900 was already a profitable
  T-for-Q trade; break-even is 780 T/qubit removed). No build, no kernel, no
  submission.
