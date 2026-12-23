# Exp-320: Chemistry coefficients in the staged newer portfolios

Only the named Chemistry NPZ and fifteen Chemistry loaders are read from four previously downloaded, SHA-pinned archives. No other problem-family payload or notebook algorithm is opened. The current portfolio is account submission 60321813 (COMPLETE 33.88501), not the older exp-258 coefficient file.

All four sources have exactly the retained U values, angle words, tree and shapes. Current, Alex and KozyKappa also have the same fifteen loader hashes as the exp-258 native receipt; their per-pass static loader total is 3,220 Toffoli-like gates. Submission 60327337 has fourteen different loaders and a static total of 3,415. Those changed loaders are not assigned the retained native proof or adopted.

The official evaluator combines each source's coefficient arrays with the retained verified loaders. This pairing is explicit: their complete angle tables, tree, U, shapes, fixed symmetry shifts and beta agree. Resources recompute to the retained native resource dictionary exactly. The original 78,016-shot receipt and fifteen byte identities supply loader evidence; no new loader simulation or fresh assembled-native receipt is claimed. Before comparing new coefficients, the original evaluator reproduces the exp-258 cost.

| Coefficient source, with retained loaders | Official Chemistry cost |
|---|---:|
| Current account portfolio | 244,109,795.1810493 |
| [Alex](https://www.kaggle.com/code/alexchilton/33-89-lb-which-circuits-survive-private-salt) | 244,109,794.9368852 |
| [KozyKappa](https://www.kaggle.com/code/kozykappa/vqcc-33-87811-lb-adaptive-phase-refinement) | 244,109,794.93905452 |
| Existing team submission 60327337 | 244,109,794.94660443 |

All four pass the official accuracy, gap-domain and floor gates. The best saving against the actual current coefficients is only **0.2441641**, roughly **1.0002e-9** of the component cost. These are component calculations, not new Kaggle scores. This negligible gain does not warrant a quota-consuming submission. No new archive is built or submitted, and no conclusion about the team's other components is drawn.

The evidence narrows the next useful work: these staged coefficient refreshes do not close the leaderboard gap. The separate exp-314 rank relaxation still does not supply a feasible grouped/quantized factorization. A materially better Chemistry candidate needs a new feasible factorization or a loader implementation with demonstrated resource savings, followed by the appropriate official checks; these small coefficient deltas are not such a candidate.

```powershell
.\.venv\Scripts\python.exe -u tmp/github_publish/experiments/exp-320/extract_chemistry.py
$env:OPENBLAS_NUM_THREADS='2'
.\.venv\Scripts\python.exe -u tmp/github_publish/experiments/exp-320/evaluate_coefficients.py
```

Run from the workspace root with the four pinned staged archives, retained NPZ, native receipt and official Chemistry evaluator. Extraction requires a fresh `tmp/exp320` directory. The small inventory, coefficient metrics and validation hashes are in [the evaluation folder](../../evals/2026-12-23-exp320/); NPZ and circuit binaries remain ignored.
