# Exp-377: ranks 3–10 public VQCC artifact search

## Outcome

No public source matching the current leaderboard scores was found for ranks 3–10 in the captured full leaderboard. Owner inventories covered all 28 usernames from those eight teams across Kaggle kernels, datasets, and models; kernels were checked both with the competition filter and across each owner's public kernels. Only two older VQCC milestone projects surfaced, from members of the rank 6 and rank 9 teams.

| Current rank | Team | Current score | Public VQCC artifact found |
| ---: | --- | ---: | --- |
| 3 | Z³C¹onverG¹ence | 37.25066 | None |
| 4 | Md Boktiar Mahbub Murad | 37.16557 | None |
| 5 | VAGO Superposition | 37.02372 | None |
| 6 | Yicheng/Taisei/Angus/Thembones | 36.91755 | Older ThemBones milestone, labeled 31.67924 |
| 7 | insane in the m-brane | 36.90830 | None |
| 8 | Quantum agent | 36.87934 | None |
| 9 | Slow and Steady | 36.82152 | Older milestone submission, no overall score label in notebook title |
| 10 | Quantum Leap | 36.73633 | None |

## Older public artifacts

### Rank 6 member: Danish / ThemBones

The public [Gift from ThemBones VQCC 31.67924 notebook](https://www.kaggle.com/code/danishlynxthembones/gift-from-thembones-vqcc-31-67924) was last run on 2026-11-20. Its title and embedded result table label the portfolio **31.67924** (neighboring DQI tickets are 31.67924–31.67925). The source embeds official-verifier results for local salts, but this is not the current rank 6 score of 36.91755.

The attached [ThemBones milestone generators](https://www.kaggle.com/datasets/danishlynxthembones/vqcc-thembones-milestone-generators) and [milestone set](https://www.kaggle.com/datasets/danishlynxthembones/vqcc-thembones-milestone-set) both declare Apache-2.0. The notebook says the set is an older milestone and describes its score, tickets, and source lineage. I pulled only notebook source and metadata, and inspected dataset metadata/file listings; I did not download its output bundle.

### Rank 9 member: Slow and Steady

The public [VQCC Milestone Submission (Slow and Steady) notebook](https://www.kaggle.com/code/paritoshtripathi5/vqcc-milestone-submission-slow-and-steady) was last run on 2026-11-20. Its title has no overall score label. Its notebook only copies a pinned `submission_zip.bin` and checks SHA-256 `bdcf023891d6b2116f5d3658c3f08b93c5f30810a0cfeb4be5734ee7c30c4a76`; its description lists older per-task costs. The attached [VQCC Milestone Circuits dataset](https://www.kaggle.com/datasets/paritoshtripathi5/vqcc-milestone-circuits) declares Apache-2.0 and describes old invsqrt/DQI circuits plus credited chemistry circuits. This does not identify the current rank 9 score of 36.82152. I did not download or replay the output archive.

## Decision

The two public artifacts are dated milestone releases, not sources for the teams' current rank 6 or rank 9 scores. No public artifact from ranks 3, 4, 5, 7, 8, or 10 surfaced in the owner inventories. Nothing here is a candidate improvement over the current portfolio reference of 34.03365: the only explicit overall score label is the older 31.67924 release, while the Slow and Steady notebook exposes no current overall verifier result.

This is a bounded public-source no-go. No output archives were fetched, no circuit was replayed, no verifier or submission was run, and no score-improvement claim is made.

## Evidence

- `rank3-10.csv` is derived from the full leaderboard snapshot captured in exp-371.
- `owner-inventory/` preserves 112 CLI responses: kernels, datasets, and models for all 28 usernames, plus unfiltered owner kernel inventories.
- `sources/` contains only the two relevant notebook sources, their metadata, and dataset metadata/file listings; no circuit payloads.
- `eval_receipt.json` records the usernames, current ranks/scores, licenses, notebook score evidence, and key hashes.
- `source_manifest.sha256` hashes all captured inputs and sources.
