# VQCC public frontier rescan — 2026-12-31 14:12 UTC

Read-only Kaggle CLI rescan captured through 14:12:39 UTC, plus public notebook outputs completed at 14:09 UTC. The only remote write was our requested submission `60773620`; no other Kaggle write was made.

## Leaderboard and account state

- The public leaderboard snapshot places **Entangled Team** first at **38.57265**.
- Team **T-Hans7** is rank **525 / 6,162** at **34.03347**.
- Exp-363, ref `60772056`, is `COMPLETE` at **34.03347**.
- Exp-364, ref `60773620`, was still `PENDING` at the last poll. Do not count the source V4 score as our result until Kaggle finishes.

## New public code and output

### Avazaku — CX-clean V4 portfolio

The 13:50:41 UTC output is an 18-member archive with SHA-256 `d3e4d4cf749f30a4073b5940f928081d10466010dcaeace1731f0dc13e4cfd38`. Its CRC and all 18 member hashes match the source receipt. It carries InvSqrt `1cfa2a72`, DQI `0ace79af`, V4 chemistry weights `0fd9ad9c`, and 15 rewritten chemistry loaders.

The official chemistry receipt reports PASS on 78,016 shots and on a repeat, with 405 qubits and 12,798 Toffolis. The V4 weight score is unchanged at `242,895,129.74086997`; the loader rewrite reduces instructions from 782,123 to 471,763 without reducing paid Toffolis. The source reports V4 at 34.03365 and V20 at 34.03347. We submitted this distinct archive as exp-364; its own Kaggle score remains pending. Source: [Avazaku notebook](https://www.kaggle.com/code/avazaku/cx-cancellation-across-12-839-gates).

### Alex Chilton — V180 inverse square root

The 13:47:31 UTC notebook records Atakan Aldemir's `1cfa2a72` at default-salt cost `58,449.50208`, with the worst observed error at 0.9987 of tolerance. It is not in the notebook's eight-salt study and is not independently board-scored. The artifact is included in exp-364's archive; no separate submission is justified from this source alone. Source: [Alex Chilton notebook](https://www.kaggle.com/code/alexchilton/34-03-lb-which-circuits-survive-private-salt).

### Moran Zavdi — Carry On Reuse

The 13:40:55 UTC run completed at 14:09 UTC. Its 18-member archive SHA-256 is `b74efcb254d18d4bdcf58de40f0c162146efa5fc9f87c5d6a7bf1a567329734e`. All three official default-salt verifiers pass; the computed portfolio score is `34.03349842`, only `0.00002842` above the confirmed account score. Its extra DQI `val-salt-1` check has two value errors and lowers the recomputed portfolio score to `33.93744135`. We did not submit it. Source: [Moran Zavdi notebook](https://www.kaggle.com/code/moranzavdi/vqcc-carry-on-reuse).

## Decision and next step

Exp-364 is the best distinct submission found in this scan, with a source portfolio score of 34.03365 and matching V4 chemistry paid cost. Kaggle has not confirmed its score yet. Carry On Reuse is too salt-fragile for another submission. The public leader gap remains **4.53918** points from our last confirmed score, so none of these public portfolio changes materially approaches Top 1. Keep the remaining daily submission available until a candidate clears both score and verifier-robustness gates.

## Method

Used Kaggle CLI for leaderboard and submission status, kernel list/status, and notebook output. The downloaded leaderboard is staged under ignored `tmp/exp364-public-board/`; Carry On Reuse output and Avazaku receipts are staged under ignored `tmp/`. No archive or copied third-party circuit was added to this repository.
