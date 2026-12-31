# Exp-388: top-team public artifact refresh

## Outcome

The public Kaggle search found no new score-improving artifact attributable to the current leader, **Entangled Team**. Its score and membership match Exp-371. The newest public notebook in the competition listing is by another author, and the five leader members' public inventories still surface only Tony Li's older 32.85306 notebook and its datasets.

## Current leaderboard evidence

The first downloaded full leaderboard archive contains 6,180 rows and has embedded CSV timestamp **2026-12-31 20:05:52 UTC**. It ranks Entangled Team first at **38.57265** (team ID `17180610`; last submission 2026-12-31 05:02:33 UTC), followed by Cong Lu at **37.68415** and Z³C¹onverG¹ence at **37.44022**. Entangled Team is the only team above 38 in this snapshot. Its members remain `jackvd`, `jsday96`, `maciejsypetkowski`, `tonylica`, and `yeoyunsianggeremie`.

A separate live top-10 query returned the same first three scores. A second full leaderboard download has embedded CSV timestamp **2026-12-31 20:20:46 UTC**, again with 6,180 rows and Entangled Team at rank 1 with 38.57265. This confirms no leader-score change between Exp-371's 18:00:03Z snapshot and the 20:20:46Z refresh.

Our public team row was rank **525** at **34.03365** in the 20:05:52Z CSV and rank **526** at the same score in the 20:20:46Z CSV, with 120 submissions in both. The rank changed by one while the score and submission count stayed the same. This is leaderboard context, not a local verifier result.

## Public artifact search

The latest 100 competition kernels, sorted by `dateRun`, contain no kernel reference owned by one of the five Entangled Team members. The newest row is Mirza Ishran's [VQCC: BDD-QROM & Elbow CCX Compiler](https://www.kaggle.com/code/mzishran/vqcc-bdd-qrom-elbow-ccx-compiler), last run 2026-12-31 20:00:50 UTC. It is not a team-member artifact and was not downloaded or executed in this search.

Owner-filtered public inventories were refreshed for kernels, datasets, and models:

| Member | Public inventory | VQCC result |
| --- | --- | --- |
| `jackvd` | Kernels not found; no datasets or models found | None surfaced |
| `jsday96` | 4 kernels, 20 datasets, 2 models | None surfaced |
| `maciejsypetkowski` | Kernels not found; no datasets or models found | None surfaced |
| `tonylica` | 30 kernels, 13 datasets, no models | One older [Quantum AI 32.85306 Ready](https://www.kaggle.com/code/tonylica/quantum-ai-32-85306-ready) notebook and its generator/input datasets |
| `yeoyunsianggeremie` | 49 kernels, 20 datasets, 28 models | None surfaced |

The Tony Li notebook was last run 2026-11-21 and its public release label is 32.85306, below the team's 34.03365 working score. Exp-371 already checked its saved output: the bundle and DQI member matched their published hashes, but the log contained no official verifier result. Its DQI file hash was `4b5721411adc239f61fc11c773a2358b75dfe7cb15586efae4f0459c77d77e52`, the previously known donor hash. This refresh found no newer team-owned component hash or score receipt.

## Discussion evidence

The first two pages of the newest and active topic lists were captured. A Dec 31 topic by `manwithacat` is titled “three DQI picks in a day take the public best to 34.03365, and Entangled Team reaches 38.57”; its thread has no comments. A Dec 26 topic reports Entangled Team passing 38, also with no comments. A separate post about families across 1,018 public notebooks has one comment about attribution and DQI failure assumptions, not a leader-team component or verifier receipt. Discussion titles support the timeline but do not expose a solution artifact; the Kaggle leaderboard remains the source for the exact score.

## Decision and limits

No new public candidate is promoted. This was a read-only search of public leaderboard, kernel, dataset, model, and discussion listings. No external notebook was run, no local verifier was run, no private submission was accessed, and no Kaggle submission was made. The raw Kaggle responses are retained locally under `snapshots/` and `topics/`; the folder `.gitignore` excludes those captures from Git so the checked-in record stays small. `source_manifest.sha256` records their hashes.

See [Exp-371](../exp-371-current-top-team-public-artifact-search/audit.md) for the earlier notebook and bundle inspection.
