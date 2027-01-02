# Exp-451 - A-25 public screen

Source: [Kaggle notebook](https://www.kaggle.com/code/varianceofx/a-25-cheaper-dqi-decoder-is-not-a-rewrite). Catalogued run: 2026-11-18 08:16 UTC. Notebook section 8 states score 28.14701, ref `58453770`, dated 2026-11-17; that date differs from the catalogued run timestamp, which is not in the notebook.

## Finding

This is a negative screen, not an achieved 25% reduction. The notebook pins the expected output archive SHA-256 to `e766c5e60c1b3b43f73132a3c68ea7bc51bb6cca79967f62d88ef46b8dc681d8` and `dqi.kmb` to `61c8348d6e85bb0259c4b89f14be9a2834c77bf8a680cf79959bf5e1089cf5de`. It says the archive copies the public bundle and adds no circuit bytes of its own. The baseline scored DQI cost is `T = 367,118.17`; `274,434` is the target (-25.2%), equivalent to reducing GF(2^12) multiplications from 7,668 to 5,462. The tested mechanical rewrites fail; even the two blocked levers together leave `T = 291,769`. The stated next step is a different key-equation algorithm.

## Decision

Not an actionable DQI candidate against V40: its estimated DQI cost is about 346.4B versus V40 at about 304.2B. The notebook has no saved cell outputs, official verifier PASS receipt, or observed shot/error counts. Its hashes and leaderboard result are notebook claims, not run receipts.
