# Frontier status — 2026-12-18

## Kaggle evidence

- CLI leaderboard top row: Entangled Team, score `36.81243`, team id `17180610`, public submission ref `60062363`.
- The top archive and its details return HTTP 403 for this account. No public kernel or model exposes the 36.x artifact.
- Publicly accessible frontier remains the 33.64 family. Exp-200 completed at `33.64356`; exp-201 ref `60063405` completed at `33.64372`.
- The account reports `5` submissions today, `0` remaining, `71` lifetime submissions.

## Exp-202

The archive is locally verified and is the strongest staged candidate. It was attempted once after the quota check, but Kaggle returned HTTP 400 while creating the submission and produced no ref. This is recorded as a quota exhaustion result, not as a score.

- Archive SHA-256: `002d33b0f41b9de18aec07bcac32f89228d4d86b4059485fca3d002dc48aedf7`
- Chemistry verifier: PASS, score `244110076.88692507`
- ZIP: 18 members, CRC PASS

## Decision

Keep exp-202 staged for the next quota window. Do not submit weaker public duplicates. Continue searching only for a public, verifiable component that can materially close the gap to 36.81243.
