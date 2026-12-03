# exp-142 — Kaggle access and frontier gate

## Result

- Kaggle CLI lists the competition and confirms the account is entered at rank 159.
- Existing best owned submission is ID `59272114`, public score `33.62285`, rank 94.
- The leaderboard endpoint remains blocked with `403` until the web account accepts the competition rules.
- The web tab is at Kaggle sign-in and handed off for user authentication.
- Latest public source audits still do not expose a reproducible source-owned candidate below the approximate DQI gate `255,525,221,514.835`.
- The documented paired ABI probe remains a component-only result and is closed for full build.

## Decision

No new archive is submitted from this checkpoint. A terminal Kaggle score is required before any Top-1 claim.

## Next checkpoint

After web sign-in, accept rules, refresh CLI access, and inspect the current leaderboard. Continue with one bounded source-owned optimization only if its static resource gate passes.
