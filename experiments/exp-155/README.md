---
id: exp-155
title: Screen latest public leads after exp-154
task: portfolio
date: 2026-12-05
status: closed_no_go_latest_public_screen
---

# exp-155 — latest public lead screen

## Snapshot

- Latest downloaded public leaderboard: `evals/leaderboard-2026-12-04T195849Z.csv`.
- Rank 1 remains Entangled Team at **35.26648**.
- Exp-154 remains the measured baseline at **33.62344**.

## Candidates screened

- `mzishran/google-quantum-ai-chemistry-refit-frontier`: its `verification.json` explicitly says `new_candidate: false` and projects only `33.62341`.
- `alexchilton/33-62-lb-which-circuits-survive-private-salt`: the latest output has the same 18 member hashes as exp-154 (`19ac00a3`, `3fb3bafb`, and `738527f3` chemistry); it is a repackaged baseline.
- `mizeroluckygall/quantum-circuits-33-62344-one-norm-kink-refit`: same DQI/invsqrt; chemistry cost `244,296,642.64`, slightly worse than exp-154's `244,296,642.57`.
- `thomasgamet/quantum-attempt-reset`: exact phase refit remains the same `19ac00a3` inverse and its receipt reports GM `33.572112`; no measured public improvement.
- `danielvking/vqcc-loader-cost-decoded-words-gauge`: reuses the Aaron bundle and reports the existing 6,450 mean Toffoli chemistry loader cost; no new portfolio score or archive improvement.
- `znidhal/verifiable-quantum-circuit-compilation`: starter/verifier inspection output; no declared score improvement.
- Local Dennis amplitude-refit chemistry archive: official chemistry verifier PASS at `244,297,345.79`, worse than exp-154.

## Decision

Close the current public lead queue. None supplies a complete, measured portfolio above `33.62344`; no submission was made. The next useful work must target a real DQI or width reduction and include a complete 18-member archive plus verifier receipts.
