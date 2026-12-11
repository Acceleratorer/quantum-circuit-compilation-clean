---
id: exp-164
title: DQI width (Q²) headroom screen — is narrowing the missing lever?
task: dqi
tests: []
direction: none
status: done
date: 2026-12-11
commit: <filled at commit>
result: Prediction held. Width lever from Q=900 to the 840-bit syndrome floor is worth +1.58 portfolio points at unchanged T (33.632 -> 35.215), reducing the residual T requirement from -16.14% to -3.73%; pure width ties only below the payload floor (Q<=824.2), so 840 + a small T cut is the realistic route. Arithmetic only, no build.
---

# exp-164 — DQI width headroom screen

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
(`experiments/exp-164/width_gate.json`, run through `width_gate.py`). The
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
- Tool: `experiments/exp-164/width_gate.py <cfg.json>` prints the full report
  as JSON (score, required factor, T bound at fixed Q, Q bound at fixed T,
  the width sweep from 900 to the 840 floor, and each task's single-lever
  requirement).
- No circuit is built, no kernel is run, no submission is made.

## Results

Run 2026-12-11: `.venv/Scripts/python.exe -I -B experiments/exp-164/width_gate.py
experiments/exp-164/width_gate.json`. Full output in `report.json`; arithmetic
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

## Conclusion

Prediction held on every figure. The screen confirms two things:

1. **The width lever is real and large.** Moving from Q=900 to the 840-bit
   syndrome floor is worth `+1.58` portfolio points with *no* change in Toffoli
   count — versus the standing plan's demand for a ~15–20% T reduction, which
   no source-owned screen has reached. Down to 840, the residual T requirement
   falls to **−3.73%**, a margin well inside what a re-synthesised decoder could
   plausibly absorb.
2. **Pure narrowing cannot finish alone.** Q=824.2 is needed to tie on width
   alone, which is *below* the 840-bit payload floor, so 840 + a small T cut is
   the realistic route. The floor at today's T already clears our entry by 1.58
   points and leaves only 1.12 points to the leader.

This is score-equivalence arithmetic, not a measured leader component, and it
does not establish that a 840-qubit build is reachable. It does overturn the
framing in `knowledge/plan.md`: the objective has been stated as a T-only gate
(~266,620 mean T at Q=890), which hides the cheaper lever. Next step: a width
ledger of the retained DQI builder (see below), which this experiment does not
attempt.

## Next step (separate experiment)

If the arithmetic holds, the concrete engineering question is whether the
retained DQI generator can be re-synthesised at a smaller peak width. That
needs its own source screen: a width ledger of the current builder (peak-live
per stage, as in exp-010 for invsqrt) and a specific compaction plan (register
re-use / reordering / narrower intermediates), with an explicit T-regression
budget of ≤3.7%. This experiment does not attempt it.

## Status

- 2026-12-11: README + `width_gate.py` + `width_gate.json` + `report.json` +
  test written; arithmetic run locally (7/7 tests pass). No build, no kernel,
  no submission. Next: width ledger of the retained DQI builder; the
  fresh-receipt re-run and any kernel work still need Kaggle auth.
