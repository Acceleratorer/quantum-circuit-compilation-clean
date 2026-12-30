# Exp-345: refreshed chemistry component scan

The refreshed `prvsiyan/vqcc-frontier-components` dataset (updated 2026-12-30) contained seven new factorization families. I reused the 15 loaders from `anazemcev_768ecd49` and ran each downloaded `submission.npz` through the official `dfthcsos` verifier at its default 64 shots per address. All seven passed, but every score was higher than the incumbent chemistry cost `242895129.49325058`; the best was `244110076.88692507` (`kozykappa_a2031a09`). The datasetâ€™s own `chem_fa5f2626` metadata also reports `242895129.502018`, slightly above the incumbent.

The distinct InvSqrt candidate from exp-344 was not promoted: its 262,144-shot screen cost `58503.56750226871`, and its long full audit was stopped after it produced no result for more than an hour.

Decision: **NO_SUBMIT**. Full verifier outputs and SHA-256 values are in [`chemistry_frontier_scan.json`](../../evals/2026-12-30-exp345/chemistry_frontier_scan.json).
