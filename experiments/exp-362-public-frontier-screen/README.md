---
id: exp-362
title: Live leaderboard and public portfolio frontier screen
task: portfolio
status: closed_no_improving_public_candidate
date: 2026-12-31
result: The 12:58:59Z leaderboard keeps the leader at 38.57265 and the account at 34.03343; the inspected public portfolio run predicts 34.02427 and marks itself not submit-worthy.
---

# Exp-362 — live leaderboard and public portfolio screen

## Live result

The Kaggle CLI snapshot at 2026-12-31 12:58:59 UTC has 6,158 CSV rows:
6,157 ranked teams and one rank-zero sample row. Entangled Team remains first
at **38.57265**. AnhBaChaCu remains at **34.03343**, now rank **656 / 6,157**,
for a **4.53922** gap. Compared with the 12:17:05Z snapshot, five ranked team
IDs were added and 47 existing teams raised their best score. The account's
score did not change.

T-Hans7 (team ID 17665794) appears at rank 508 with **34.03347**, 0.00004
above the account best. The Kaggle CLI user search for `thans7` returned no
public notebook, and the leaderboard CSV does not identify its submission
archive.

## Public portfolio output

The public [VQCC leaf-port chemistry swap notebook](https://www.kaggle.com/code/ghazarosbarseghyan91/vqcc-leaf-port-chemistry-swap)
has a 2026-12-31 12UTC run. Its downloaded public `run_summary.json` records a
PASS for the three component verifiers on that run's default salt, but its
assembled set `54879dd2+8c412818+0fd9ad9c` is predicted at **34.024266** and
`submit_worthy` is false. The recorded best realized score was 34.03312.
Its DQI part is the known `8c412818` circuit; the run does not expose a new
source-owned DQI construction or a stronger candidate. The public output ZIP
hash is recorded in the structured receipt; it is not copied into this repo.

The [VQCC Carry On Reuse notebook](https://www.kaggle.com/code/moranzavdi/vqcc-carry-on-reuse)
also references existing public circuit parts. Kaggle returned no output
artifacts for that notebook in this scan.

After that first screen, I pulled the public output for
[Road to 259th: 34.03347 Quantum Public Lab](https://www.kaggle.com/code/katsudonchan/road-to-259th-34-03347-quantum-public-lab)
and its linked [Mizeroluckygall v53 portfolio output](https://www.kaggle.com/code/mizeroluckygall/quantum-circuits-one-norm-kink-v53-fast).
The latter exposes an 18-member archive with SHA-256
`733a0ef8570d3c4b8b95dc46fc486fb213aa4b7ee80628807ac121ca17340f22`.
Its receipt identifies InvSqrt `54879dd2`, DQI `0442e3c9`, and Chemistry
`31f132eb`, all PASS on that public run; the original notebook log records
34.03347 at ref `60767353`. The DQI had zero errors in one 102,400-shot check.
The source notebook cautions that this is not a private-salt guarantee and
identifies the DQI as a one-CX-pair salt-draw variant of earlier public work.
This is a real public-score lead, but only a **0.00004** gain over our current
confirmed score, not a Top-1 route. Exp-363 records the exact archive and the
new account submission separately.

## Decision

The public 34.03347 archive is the best newly found public-score candidate,
but its DQI has no private-salt evidence and the improvement is only 0.00004.
It has been sent once as a separate account submission; its score is still
pending. This
does not change the source-level Top-1 frontier or the confirmed account
score until Kaggle completes it.

No source code was changed and no verifier was run locally. See the
[leaderboard receipt](../../evals/2026-12-31-live-leaderboard-125859Z.json),
[public scan receipt](../../evals/2026-12-31-exp362-public-frontier-screen.json),
[submission follow-up](../exp-363-public-portfolio-reproduction/README.md),
and [run log](../../log/2026-12-31-exp362-public-frontier-screen.md).
