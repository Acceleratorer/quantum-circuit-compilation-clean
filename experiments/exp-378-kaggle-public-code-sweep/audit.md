# exp-378 — Public Kaggle code sweep

**Captured:** 2026-12-31 18:56 UTC
**Question:** Is there a reproducible public circuit source that beats the 34.03365 reference?
**Decision:** No-go for submission from this sweep.

## Leaderboard context

The task reference was 34.03365. A live Kaggle CLI read at capture time returned a public leaderboard leader score of **38.57265** (team ID 17180610, “Entangled Team”). The 34.03365 value is therefore a stale comparison point for the current top rank. The leaderboard snapshot is in `snapshots/live-leaderboard-top20-20261231.out`.

The live first page of recent competition kernels matched the saved 31 Dec listing. The code/model searches did not expose a public circuit archive or source that explains the current leader score. A score in a notebook title or a local verifier projection is not treated as a Kaggle leaderboard result.

## What was checked

- Saved Kaggle competition kernel listings sorted by recent run and score, plus a live recent-run page of 50 notebooks.
- Searched Kaggle datasets and models for `vqcc` and quantum-related terms. The `vqcc` model search returned one negative-result factorization model; it contains no circuit or score.
- Pulled eight plausible public notebook source snapshots and their Kaggle kernel metadata.
- Fetched **only `.log` outputs** for six candidate notebooks. No submission ZIP or dataset contents were fetched.
- Retrieved metadata only for four referenced datasets to record their declared aggregate license.
- Compared notebook claims with saved run logs. No candidate was submitted or re-run locally.

## Candidate evidence

| Public notebook | Evidence in saved run log | Result against 34.03365 |
|---|---|---|
| [Moranzavdi — VQCC Carry On Reuse](https://www.kaggle.com/code/moranzavdi/vqcc-carry-on-reuse) | Default-sample composite score **34.03356888**; inverse, chemistry, and DQI default verifiers pass; DQI also passes two validation salts. The score is a local/default-sample calculation, not a leaderboard result. | Below by 0.00008112; no-go. |
| [Mzishran — dfthcsos Joint QROAM & FP64 Opt](https://www.kaggle.com/code/mzishran/vqcc-dfthcsos-joint-qroam-fp64-opt) | Chemistry baseline passes; optimization exports zero changed members and reports zero deterministic cost drop. Estimated LB remains 34.03343; notebook says skip submit. | No improvement; no-go. |
| [Ibrahim Bamieh — VQCC Veritas](https://www.kaggle.com/code/ibrahimbamieh/vqcc-veritas-multi-salt-verified-circuit-compiler) | Chemistry verifier passes at 242,895,129.4933; inverse preflight passes at 58,450.2779; 18-member archive is assembled and hashed. Log has no full portfolio score or DQI run. | Incomplete score evidence; no-go. |
| [Ghazaros — VQCC leaf-port chemistry swap](https://www.kaggle.com/code/ghazarosbarseghyan91/vqcc-leaf-port-chemistry-swap) | Notebook log reports an existing best of 34.03312. Its trial set predicts 34.024266 and is explicitly marked not submit-worthy. | Below; no-go. |
| [Adil Tajdar — Parity Carry Reuse](https://www.kaggle.com/code/adiltajdar/vqcc-parity-carry-reuse-credited) | 131,072 local assignments pass for each checked path; inverse verifier improves the saved component cost. The notebook's rounded projection is **33.96737**. | Below; no-go. |
| [Youdai — 34.03365 Phase-Sharing Fork Check](https://www.kaggle.com/code/youdai0429/34-03365-phase-sharing-fork-check) | Verifies the phase identities, DQI, chemistry, and inverse on default and notebook-validation salts. The log does not show a new combined leaderboard result. | No evidence of beating the reference; no-go. |

Other inspected candidates were not stronger: the CX cancellation notebook says the paid chemistry Toffoli count is unchanged, and the seven-controls notebook reports instruction reduction with the same static paid-gate count.

## License and publication notes

Kaggle dataset metadata declares `apache-2.0` for `manwithacat/vqcc-apache-public-picks` and `manwithacat/vqcc-apache-public-circuits`. It declares `other` for `prvsiyan/vqcc-frontier-components` and `ghazarosbarseghyan91/vqcc-combo-candidates`. Those are aggregate dataset labels and do not establish a license for each circuit or each notebook.

The notebook source snapshots are retained here for local audit. The available kernel metadata files do not establish notebook licenses. Keep these raw snapshots out of a public Git push unless their individual license terms are confirmed. The audit and provenance links can be published without copying their source code.

## Limits

Local/default-salt verifier costs and projected scores do not establish hidden-salt leaderboard performance. The source notebooks were not executed again; the conclusions are limited to their saved logs, source text, metadata, and Kaggle API listings. This sweep found no supported candidate to submit and made no Kaggle write, Git commit, or push.
