---
id: exp-457
title: January 2 public frontier and candidate identity refresh
task: portfolio
tests: Kaggle CLI leaderboard, public kernel source and output receipt audit
status: closed_no_go_no_new_candidate
result: The 34.07082 phase-correction DQI is the already rejected Exp-450 hash; the fresh InvSqrt/Chemistry optimizer accepts no cost improvements.
---

# Exp-457 · January 2 public frontier refresh

## Question

Did the newest public notebooks expose a better reproducible portfolio candidate
than V40, or a path toward the 38.59177 leaderboard leader?

## Live board

The full Kaggle CLI download generated at 2027-01-02 17:18:28 UTC has 6,301
ranked rows. AnhBaChaCu (team 17349145) is 775th at 34.07063; Entangled Team
remains first at 38.59177, a 4.52114-point gap. Refs 60858121 and 60856815
remain COMPLETE at 34.07063. The raw snapshot and structured receipt are
[here](../../evals/2027-01-02-live-leaderboard-171848Z.json) and
[here](../../evals/leaderboard-2027-01-02T171828Z.csv).

## Public leads checked

- [Youdai's 34.07082 phase-correction fork check](https://www.kaggle.com/code/youdai0429/34-07082-phase-correction-fork-check)
  reports DQI hash `fd89f5dc12dd4291ac4525e786de64a2829742252fe04b1e5513618b0f83e729`,
  a 102,400-shot default PASS, zero value/phase errors, and 315,286.108457 mean
  Toffolis. This is the exact DQI candidate already screened in [Exp-450](../exp-450-phase-correction/README.md).
  Its `val-salt-1` had one value error and the three-panel mean cost projected
  34.053456, below V40. Do not submit it.
- [Mrkunkun's exact-portfolio reproduction](https://www.kaggle.com/code/mrkunkun/34-07082-exact-public-portfolio-quantum)
  claims the same 34.07082 lineage, but its latest output stops with
  `StopIteration` while searching for the expected parent archive. The run did
  not produce a submission archive, so it supplies no independently rebuilt
  candidate.
- [MZishran's InvSqrt/Chemistry optimizer](https://www.kaggle.com/code/mzishran/vqcc-exact-invsqrt-chem-optimizer)
  verifies its input portfolio at 34.07082, but rejects the InvSqrt rewrite
  because its measured cost is higher and reverts all 15 Chemistry loader
  rewrites because their verifier cost does not fall. Its output therefore
  retains the input score.
- [Goodpjw's one-norm refit notebook](https://www.kaggle.com/code/goodpjw2008/qcc-past-the-one-norm-kink-lb-34-0709)
  describes 34.07082 as the same sampled board result and does not provide a
  newly verified improvement in the inspected source.

The board snapshot contains 136 teams tied at 34.07082, including the Youdai
team at rank 542. That public score is only 0.00019 above our current score;
it does not materially narrow the leader gap.

## Decision

No candidate cleared both correctness and mean-cost checks. No Kaggle
submission was made. The public 34.07082 DQI remains rejected under the
multi-salt gate; the local source-owned DQI search remains the only open route
with enough score headroom to matter. A public-kernel query is a bounded scan
and does not rule out private or unindexed leader code.

See the [structured receipt](../../evals/2027-01-02-exp457-public-frontier-refresh.json)
and [command log](../../log/2027-01-02-kernel-frontier-refresh-1718Z.md).
