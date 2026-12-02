---
id: exp-129
title: Public qzip portfolio screen (Kirill QROM + Tower42)
task: portfolio
date: 2026-12-02
status: closed_no_go_score_gate
result: Kirill qzip is materially below the retained frontier; no submission
---

# exp-129 — Public qzip portfolio screen

This experiment screened the four public qzip files in
`alexchilton/qcc-schur-dqi-rebuild`, with emphasis on
`kirill_qrom_tower42.qzip`, which is a complete portfolio and claims newer
QROM/Tower42, DQI, and inverse work.

## Evidence

- qzip source: public Kaggle dataset `alexchilton/qcc-schur-dqi-rebuild`.
- The four local qzip SHA-256 values are recorded in the evaluation JSON.
- `chem_j4.qzip` passed the official DFTHC-SOS verifier locally at
  `20,966` Toffolis/pass, Q `423`.
- `chem_rustad_mm.qzip` passed at `21,922` Toffolis/pass, Q `415`.
  Both are far above the retained chemistry cost (~`249,036,082` score,
  3,304 Toffolis/pass) and cannot improve the portfolio.
- Kirill's complete portfolio extracted cleanly. Local official verifier
  smoke results:
  - invsqrt: PASS at Q `95`, score `163,807.11` on a 256-input smoke run;
  - DQI: PASS at 2,048 shots with Q `1,818`, mean T `583,422.93`, and a
    static lower bound `Q^2*T = 1.927e12`, already over six times the current
    DQI frontier score (~`3.05e11`) before repetition penalties.

The DQI full verifier was not spent because the static lower bound already
fails the score gate. No Kaggle submission was made.

## Decision

Close as a negative public-artifact screen. Keep the qzip files in ignored
staging only. Continue toward a genuinely new source-owned DQI or inverse
construction that clears the measured component gate.
