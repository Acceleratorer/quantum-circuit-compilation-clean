# 2026-12-31 — Q78 BM branch screens

## Gate

Build a complete four-symbol BM-state map within the 78-qubit DQI budget, then pass the official DQI verifier and submit a composite archive that beats the current public leader.

## Progress: seven isolated branch-domain screens fit Q78

| BM case | Peak Q | Static T | Selected cases | Evidence |
| --- | ---: | ---: | ---: | --- |
| p=0, q=0, w=0 | 78 | 803 | 14 | [receipt](../experiments/exp-393-dqi-state-oracle/pivot_state_p0_q0w0.json) |
| p=0, q=0, w!=0, direct attempt | 97 | 1,630 | 36 | [receipt](../experiments/exp-393-dqi-state-oracle/pivot_state_p0_q0wnz.json) |
| p=0, q=0, w!=0, streamed inverse | 78 | 1,681 | 36 | [Exp-400 receipt](../experiments/exp-393-dqi-state-oracle/pivot_state_p0_q0wnz_exp400.json) |
| p=0, q!=0 | 78 | 1,308 | 64 | [Exp-401 receipt](../experiments/exp-401-p0-qnonzero/result.json) |
| p=1 | 78 | 719 | 50 | [receipt](../experiments/exp-393-dqi-state-oracle/pivot_state_p1.json) |
| p=2 | 78 | 684 | 13 | [receipt](../experiments/exp-393-dqi-state-oracle/pivot_state_p2.json) |
| p=3 | 78 | 717 | 4 | [receipt](../experiments/exp-393-dqi-state-oracle/pivot_state_p3.json) |
| p=4 | 78 | 693 | 2 | [receipt](../experiments/exp-393-dqi-state-oracle/pivot_state_p4.json) |

The Q=78 rows are separate circuits, not a combined input-to-state map. Exp-401 is verified only on its p=0,q!=0 branch and has no off-branch identity extension. The branch checks use sampled GF(2^12) inputs, so they are not an exhaustive full-field circuit proof. Exp-398/399 provide a separate streaming state through two symbols at Q=77. Exp-403 adds a complete S2 update only for old L=0 at Q=78 and 351 static paid Toffolis; its L=1/L=2 branches are identity, and it preserves pending S3 across 28,930 structured cases with zero phase flips. Exp-404 shows that the seven branch screens cannot be directly concatenated: each rebuilds the pivot-ratio prefix, and Exp-401's divider is not defined off its q!=0 branch. Exp-406 decodes pivot-ratio code to the original prefix in place at Q=78, but the BM-state-to-pivot-code stage remains only classically checked.

## Next gate

Build one reversible BM-state-to-pivot-code stage using guarded divisions within Q<=78, then reuse Exp-406's decoder. In parallel, the branch route still needs one shared pivot-ratio prefix, mutually exclusive reversible suffix dispatch, and a q=0-safe p=0 path. Complete the L=1/L=2 S2 update and S3, verify clean off-branch behavior across the full DQI domain and salts, and integrate the map into a complete archive.

The current confirmed public score is **34.03373** (ref `60788999`); the public leader is **38.57265**, a **4.53892** gap. The latest leaderboard snapshot places the team at **516 / 6,184**.
