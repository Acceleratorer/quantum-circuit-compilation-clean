# Exp-266 — Bounded current-source InvSqrt routing search

Reused exp-222's rank-transition search after exp-265 independently reanchored the current circuit and checked every legal input for three measurement histories. The adapter loads the current inverse lane columns and derives all 127 control cuts from the current flag profiles. It never calls the old hardcoded-offset archive extractor.

The current map's pairwise integer model reports an optimum and dual bound of 13 switches per lane, versus 14 in the implemented baseline. This is a necessary resource bound in this model, not a realizable 13-switch circuit. Strengthened reversible-extension constraints give 1,931 inequalities.

The [bounded run](../../evals/2026-12-21-exp266/summary.json) allowed 64 starts, 10,000 nodes per start and 300 seconds of search/MILP time after constructing constraints. It completed 28 starts including a time-truncated final start, visiting **177,255 nodes**. The deepest prefix was **five switches**; no complete 13-switch route was found. This does not establish infeasibility. The last-class map is normalized consistently, and every emitted control cut has a physical flag-mask realization in exp-265.

Tests compare seeded rank-transition predicates against direct elimination and check the current pairwise integer bound. Old block bounds from exp-222 are not assumed: the current map differs. Even a successful partial-domain search would still require a circuit, independent phase/scratch verification, native cost measurement and full official validation. No candidate or submission is produced here. Exp-267 separately audits the interior phase terms.

```powershell
.\.venv\Scripts\python.exe tmp/github_publish/experiments/exp-266/test_current.py
.\.venv\Scripts\python.exe -u tmp/github_publish/experiments/exp-266/search_current.py tmp/exp265/contracts_full.json fresh_output --trials 64 --nodes 10000 --seconds 300
```

The output directory must be new. A JSON checkpoint is written after each completed start, preserving the best prefix, MIP status and actual budget used.
