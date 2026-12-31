# Exp-371: current top-team public artifact search

## Outcome

No public score-improving circuit or component was found for the current top team. The complete leaderboard snapshot contains exactly one team above 38: **Entangled Team**, score **38.57265**. Second place is **Cong Lu**, score **37.68415**. Entangled Team members are `jackvd`, `jsday96`, `maciejsypetkowski`, `tonylica`, and `yeoyunsianggeremie`.

The only competition-specific artifact found in those members' public Kaggle inventory is Tony Li's older [Quantum AI 32.85306 Ready notebook](https://www.kaggle.com/code/tonylica/quantum-ai-32-85306-ready), last run 2026-11-21. Its public release is labeled **32.85306**, below the current working portfolio reference of **34.03365**. The title/release label is not a verifier receipt: the saved kernel output log contains build and file-integrity checks, with no official verifier result.

## Artifact and reproducibility evidence

The notebook points to [version 2 of its generator dataset](https://www.kaggle.com/datasets/tonylica/quantum-ai-32-85306-task-generators/versions/2). Kaggle metadata labels that dataset Apache-2.0. The notebook's saved output includes an 18-file `submission.zip`; the downloaded copy matches the SHA-256 printed in the notebook log: `3843ec742064b17cd25235eaaf2630b5c7bbe2e7a3b2f6c7f791f285334ae6d5`. The archive contains `invsqrt.kmb`, `dqi.kmb`, 15 `dfthcsos` loaders, and `submission.npz`. Its 77,892,097-byte bundle was verified but is not kept in the repository; the receipt and run log retain its hash evidence.

The extracted `dqi.kmb` member hashes to `4b5721411adc239f61fc11c773a2358b75dfe7cb15586efae4f0459c77d77e52`, the historical DQI donor already identified in this repository as a lineage reference. The saved run log reports 69,782,188 instructions for that DQI file. This is not a new DQI implementation or a path to beat the current portfolio. The separate ready-input dataset labels its license `other`; this audit does not rely on it.

The public notebook source pins the generator inventory fingerprint and checks the generated files against `expected_sha256.json`. The saved run log says it verified 88 generator files and matched all 18 release files. This supports reproducing the old package from the Apache-2.0 generator dataset, but it does not establish a verifier score. We did not rerun the generator or the official verifier.

## Owner-filtered search

Read-only Kaggle CLI inventory checks covered public kernels, datasets, and models for all five leaderboard-listed members. The member inventories are saved under `snapshots/owner-inventories/`; relevant source metadata and the old notebook output are under `sources/`.

| Member | Public inventory result | Competition-relevant result |
| --- | --- | --- |
| `jackvd` | Kernel/dataset queries returned `Not found`; no public models found | None surfaced |
| `jsday96` | 4 kernels, 20 datasets, 2 models | No VQCC artifact surfaced |
| `maciejsypetkowski` | Kernel/dataset queries returned `Not found`; no public models found | None surfaced |
| `tonylica` | 30 kernels, 13 datasets, no public models | One older 32.85306 notebook and its generator/input datasets |
| `yeoyunsianggeremie` | 49 kernels, 20 datasets, 28 models | No VQCC artifact surfaced |

The leaderboard CSV itself has 6,173 rows and only one score greater than 38, so there are no other >38 teams to check in this snapshot. The member-specific inventories also show no public model or current-score notebook that supplies the 38.57265 solution.

## Decision

The 32.85306 release is a reproducible public baseline, not a score-improving candidate for the current 34.03365 portfolio. Its DQI payload is the old donor hash and its saved output has no official verifier evidence. Stop here: no candidate component is promoted, no verifier is run, and no submission is made.

## Evidence files

- `eval_receipt.json` records the unique search receipt, leaderboard facts, owner-search results, licenses, and key source hashes.
- `run.log` records the exact CLI surfaces checked and the decisive output lines.
- `source_manifest.sha256` hashes the captured leaderboard, owner inventories, notebook metadata/source, dataset metadata, and public kernel output log. The large submission bundle is omitted; its archive and DQI member hashes are in the receipt and run log.
- `snapshots/` and `sources/` preserve the retrieved public evidence.
