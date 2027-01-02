---
id: exp-458
title: January 3 live frontier and DQI inverse budget refresh
task: portfolio, dqi
tests: Kaggle CLI leaderboard and submission status; bounded public-kernel/model scan; literature cost screen
status: closed_no_new_candidate
result: leader remains 38.59177; our verified best remains 34.07063; no new candidate cleared correctness and cost gates
---

# Exp-458 · January 3 live frontier refresh

## Question

Did the current leaderboard, high-ranked public accounts, or fast formal-series
inversion expose a candidate that improves our verified portfolio or provides
a costed route to the leader?

## Live board and team submission

Kaggle's full leaderboard capture at 2027-01-02 17:54:23 UTC contains 6,302
ranked rows. AnhBaChaCu is 793rd at 34.07063; Entangled Team remains first at
38.59177, a 4.52114-point gap. A refresh at 18:08:52 UTC keeps the same score
and leader while our rank moves to 794. Both raw CSVs and SHA-256s are pinned in
the [structured receipt](../../evals/2027-01-02-exp458-public-frontier-refresh.json).

The submission-status query at 18:08:42 UTC returned ref `60876679` as
`PENDING`, with no public score. Its description includes `34.07097`; that is
not a scored result and is not present as our team's leaderboard score. The
latest completed refs remain `60858121` and `60856815`, both at 34.07063.

## Public high-score scan

The top 2–10 team/member set matches the existing [Exp-377 owner scan](../exp-377-ranks3-10-public-artifact-search/README.md).
The latest-run competition query returned 100 public notebooks and none owned
by those member handles. Owner-scoped checks surfaced only the already-known
November 20 notebooks by Danish ThemBones and Paritosh Tripathi; sampled owner
model listings had no VQCC-specific model. These public results add no
reproducible artifact for the current 36.8+ scores. Private or unlisted code is
outside this scan.

## DQI fast-inverse screen

The separate [all-shift reciprocal note](../../literature/2027-01-03-all-shift-reciprocal-complexity.md)
maps a published single-series nonscalar-operation upper bound to a 93,555T
proxy for independent shifts, above Exp-449's 82,056.065T reserve. That is a
budget-screening proxy, not an exact circuit cost or a lower bound; it does not
reject independent inversion mathematically. No exact reversible schedule or
shared all-shift construction has yet passed the complete budget gate.

## Decision

No new candidate passed correctness and cost checks, and Exp-458 made no Kaggle
submission. Keep V40 as the verified baseline while ref 60876679 is pending.
The public scan and fast-inverse estimate do not close the source-owned DQI
research path; they identify the next useful gate as an exact reversible
all-shift schedule, including zero-pivot branches, routing, restoration, and
cleanup, under the full 82,056.065T reserve.

See the [receipt](../../evals/2027-01-02-exp458-public-frontier-refresh.json)
and [command log](../../log/2027-01-02-exp458-frontier-refresh.md).
