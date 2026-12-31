# 2026-12-31 — exp-362 live leaderboard and public portfolio screen

Kaggle CLI snapshot at 12:58:59 UTC: Entangled Team remains at 38.57265;
AnhBaChaCu remains at 34.03343 and is rank 656 of 6,157 ranked teams. The CSV
contains one extra rank-zero sample row. Compared with the 12:17 snapshot,
five ranked IDs were added and 47 existing teams improved their best score.

T-Hans7 is rank 508 at 34.03347, only 0.00004 above the account score. The
`thans7` user search found no public notebook, and the leaderboard CSV has no
submission archive or ID.

The latest public leaf-port chemistry run assembles the known parts
`54879dd2+8c412818+0fd9ad9c`. Its output says all three default-salt component
checks PASS, but predicts 34.024266 against its prior best 34.03312 and marks
the set `submit_worthy=false`. Its output archive hash is in the receipt; the
archive was not copied into the repo. The carry-on-reuse notebook exposed no
output files in this scan.

A second public output exposed a full byte-pinned archive: the goodpjw2008
v53 portfolio copied by Mizeroluckygall has hash
`733a0ef8570d3c4b8b95dc46fc486fb213aa4b7ee80628807ac121ca17340f22` and
records 34.03347 at public ref 60767353. It is 0.00004 above our confirmed
score, with DQI `0442e3c9` showing zero errors in one 102,400-shot verifier
run. The notebook explicitly warns that this does not establish private-salt
robustness. The archive was submitted once as ref 60772056; its score is
pending and is tracked in exp-363.

See the [experiment](../experiments/exp-362-public-frontier-screen/README.md),
[leaderboard receipt](../evals/2026-12-31-live-leaderboard-125859Z.json), and
[public scan receipt](../evals/2026-12-31-exp362-public-frontier-screen.json).
