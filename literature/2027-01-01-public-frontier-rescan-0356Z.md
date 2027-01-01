# Public frontier rescan — 2027-01-01 03:56 UTC

## Method

Read the current Kaggle leaderboard and submissions with the Kaggle CLI. Listed the 20 newest competition notebooks by run time, checked the three newest candidate notebooks' source and metadata, and downloaded Kozykappa's `precision_audit.json` and log. Queried Kaggle Models for `vqcc`, `dqi`, and `google quantum`. Opened the competition Discussion tab through the web reader and searched indexed discussion pages.

Commands:

    kaggle kernels list --competition google-verifiable-quantum-circuit-compilation --sort-by dateRun --page-size 20 --format json
    kaggle models list --search vqcc --sort-by createTime --page-size 100 --format json
    kaggle models list --search dqi --sort-by createTime --page-size 100 --format json
    kaggle competitions files google-verifiable-quantum-circuit-compilation

## Newest public code

### Kozykappa — 34.03373 | Adding more precision

[Kaggle notebook](https://www.kaggle.com/code/kozykappa/34-03373-adding-more-precision) last ran at 03:25:32 UTC. The author says it starts from compiled artifacts and makes no new leaderboard-score or generator-eligibility claim.

Its downloaded [precision audit](../experiments/exp-419-invsqrt-c821/upstream-precision-audit.json) reports the exact c821176a InvSqrt hash passing two full-domain official-verifier panels, each with 200,540,928 shots. Costs are 58,449.105803418315 and 58,449.088449529336; both report worst error/tolerance ratio 0.9987437422238269. The report keeps DQI hash `0ace79af`; its two 102,400-shot panels report zero value and phase errors at 304,318,943,118.03 and 304,319,931,606.07.

The notebook's chemistry refit passes at 242,895,129.49810514, only 0.007223 below its parent. Its two local portfolio panel estimates are 34.03364580 and 34.03361232, both below our team's 34.03373 public best. These are local estimates, not Kaggle scores. This gives Exp-419 stronger upstream verifier evidence, but no score reason to submit the portfolio.

### ZhuRunda — VQCC Verified SOTA Portfolio

[Notebook](https://www.kaggle.com/code/zhurunda/vqcc-verified-sota-portfolio) last ran at 03:19:03 UTC and labels itself a 33.62347 portfolio. It copies circuits from a public cache and does not disclose a newer candidate above our current team score.

The 20 newest code results also include an explorer, a phase-fix check, and chemistry-only work. None reported a score above 34.03373 in the metadata or output inspected here.

## Models and discussion

Kaggle Models search returned one VQCC FeMoCo factorization negative-result model, explicitly described as having no circuit or score, and no DQI model. The generic `google quantum` query returned unrelated models. [VQCC factorization model](https://www.kaggle.com/models/manwithacat/vqcc-dfthc-negative-result-factorizations).

The live competition Discussion page returned no readable lines in the web reader. Search surfaced older posts, including [discussion 766738](https://www.kaggle.com/competitions/google-verifiable-quantum-circuit-compilation/discussion/766738), dated 2026-12-10. This is not a complete scan of current discussions.

## Decision

The current leaderboard snapshot at 03:36:10 UTC remains led by Entangled Team at 38.59177; AnhBaChaCu is 651 / 6,194 at 34.03373. No new public code or model changed our best portfolio. No submission was made.
