---
id: exp-456
title: Kozykappa 16-choice DQI archive audit
task: portfolio
tests: exact archive hash and member comparison; official verifier attempted on val-salt-1
status: not_submitted_unverified
result: exact archive has 17 V40 members and a new DQI hash; local full verification ended without a receipt after 45 minutes
---

# Exp-456 · Kozykappa 16-choice DQI archive audit

**Decision: do not submit.** The exact public output archive changes only the DQI member and reports a small local-score gain, but the latest notebook run sets `REPLAY=False` and reuses hard-coded verifier records. A local 102,400-shot run on `val-salt-1` was stopped after 45 minutes without a receipt. It did not establish a pass or failure.

## Archive and source

Source: [Kozykappa's 16-choice notebook](https://www.kaggle.com/code/kozykappa/16-choices-four-bits-fewer-toffolis), last run 2027-01-02 13:37:18 UTC. The pulled notebook SHA-256 is `1f547d429d2a591a101f40a410e4275b334b62967e39211aaada6321093aa094`. The 293,782,485-byte output archive SHA-256 is `85d8a26df8a6eca882d4af6e1e7a0d6b93e429b98fbe72b1dcd35ce46833ffdc`.

The archive contains exactly 18 members. All 17 non-DQI members match the V40 member hashes in Exp-448. The DQI member is `deb68417495a6297ed80587e7e19f7c4037e30f58546601cfbe0d816ab0bbd17`; the archive CRC and full member hash checks pass.

## Public result and limits

The notebook embeds a 102,400-shot PASS record for this DQI hash: 315,285.7501 mean Toffolis, 900 qubits, and zero reported value/phase errors. Its source explicitly leaves `REPLAY=False`, so the latest run does not execute the official verifier. The embedded estimate is 34.07087214 versus 34.07085923 for its 12-choice input, with about 49.0 million extra classical operations. This is a notebook estimate, not a Kaggle leaderboard result or a fresh verifier receipt.

The local attempt used the unmodified DQI verifier SHA-256 `f14274bc0943fb9769ddb01131be6063191a15009fe1caf1d4bdd9fd25194e65`, Python 3.12.0, `val-salt-1`, and four workers. It remained CPU-bound and returned no receipt after 45 minutes, so it was stopped. `val-salt-2` was not run. The exact archive, matching hashes, and verifier attempt are recorded in [the evaluation receipt](../../evals/2027-01-02-exp456-kozy-16-choice-audit.json).

The candidate remains unverified and was not submitted. Keep the existing V40 refs 60858121 and 60856815 as the verified baseline.
