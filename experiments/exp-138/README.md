---
id: exp-138
title: Screen public rank-1 breakthrough claims
task: all
date: 2026-12-03
status: closed_no_go_unverified
result: projected_rank1_claim_has_no_terminal_score_or_official_verifier_receipt
---

# exp-138 — Screen public rank-1 breakthrough claims

## Candidates screened

### `rishabhbafnaiiitd/quantum-circuit-compilation-rank-1-breakthrough`

The notebook title and prose claim a projected `39.14` geometric mean, but the archive is only a packaged battery. Its text contains no terminal Kaggle score, submission reference, or official verifier receipt for the claimed destructive DQI / Pi-gauge / fused-invsqrt architecture. The notebook's own code only performs checksum extraction and a structural circuit check; verifier execution is explicitly optional and catches exceptions as “Verification skipped”.

Archive evidence:

- SHA-256: `d18233c24be38801e1ca3e8b3982e4f7ecdcbf83d7b6188188b39094963f022e`
- Members: 18; ZIP CRC: pass
- `invsqrt.kmb`: `034c7c2a54d51e13aff6e62ec4c14997d3968b6c11122146c57290b1a1b8c7e2`
- `dqi.kmb`: `4e9b50b1ee34b3eaf2b7f394873c2dd3dad4cddbdd1f12a348b4323b5eb41771`
- The source text projects a score but supplies no measured cost matching that projection.

### `lucifer19/black-cat-quantum-heist-three-locks`

This is a useful public audit, not a Top-1 archive. Its receipt reports local GM `33.33945` on the selected archive and a seven-salt range `33.28848`–`33.33955`, with three salts showing one value error. It is below exp-137's claimed `33.62285` and has no reason to consume a submission slot.

### `manwithacat/the-real-150k-was-the-friends-we-made`

This public analysis archive is a measured `33.57107` local portfolio using DQI `6f292c66`, below exp-137's DQI swap. It is an analysis/selection notebook and not a better candidate than exp-137.

## Decision

`CLOSED_NO_GO_UNVERIFIED`. Do not submit the rishabh archive or any projected score based on it. The next candidate remains exp-137 (`3fb3bafb` DQI) while refs `59271837` and `59272114` are pending.
