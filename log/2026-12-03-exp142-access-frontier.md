# exp-142 — Kaggle access and frontier gate

## Result

- Kaggle rules acceptance is now effective: leaderboard access works through the CLI.
- Current leaderboard top score is `35.16799` (Entangled Team).
- Our latest owned submission remains `59272114`, score `33.62285`.
- No new source-owned candidate passed the DQI resource gate in this checkpoint.

## Decision

Keep the existing `33.62285` submission as the owned baseline. Do not submit a projected or provenance-incomplete archive.

## Next checkpoint

Only continue with a source-owned candidate whose static DQI cost is at or below the gate, then run the official verifiers and record a terminal Kaggle score.
